"""AWS Lambda judge handler: direct DynamoDB verdict persistence, S3 audit archive, and DLQ safety."""

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import unquote_plus

try:
    from judge import sandbox
except ImportError:
    import sandbox

_s3: Any = None
_ddb_tables: Dict[str, Any] = {}
MIN_REMAINING_MS = 4000


def _default_s3() -> Any:
    global _s3
    if _s3 is None:
        import boto3  # type: ignore

        _s3 = boto3.client("s3")
    return _s3


def _default_ddb_table(table_name: str) -> Optional[Any]:
    if not table_name:
        return None
    if table_name not in _ddb_tables:
        try:
            import boto3  # type: ignore

            _ddb_tables[table_name] = boto3.resource("dynamodb").Table(table_name)
        except Exception:
            return None
    return _ddb_tables[table_name]


def _remaining_ms(context: Any) -> Optional[int]:
    fn = getattr(context, "get_remaining_time_in_millis", None)
    if callable(fn):
        try:
            return int(fn())
        except Exception:
            return None
    return None


def _persist_verdict_to_ddb(
    table: Any,
    submission_id: str,
    verdict: Dict[str, Any],
    judged_at: str,
    user_id: Optional[int] = None,
    problem_id: str = "",
    language: str = "python",
) -> bool:
    if table is None or not submission_id or submission_id == "unknown":
        return False
    try:
        expr_vals: Dict[str, Any] = {
            ":st": verdict["status"],
            ":pc": int(verdict.get("passed", 0)),
            ":tc": int(verdict.get("total", 0)),
            ":mt": int(verdict.get("max_time_ms", 0)),
            ":vd": json.dumps(verdict.get("results", []), ensure_ascii=False),
            ":msg": str(verdict.get("message", "")),
            ":ja": judged_at,
            ":rs": False,
        }
        update_expr = (
            "SET #st = :st, passed_count = :pc, total_count = :tc, "
            "max_time_ms = :mt, verdict_detail = :vd, message = :msg, "
            "judged_at = :ja, rds_synced = :rs"
        )
        if user_id is not None:
            update_expr += ", user_id = if_not_exists(user_id, :uid)"
            expr_vals[":uid"] = int(user_id)
        if problem_id:
            update_expr += ", problem_id = if_not_exists(problem_id, :pid)"
            expr_vals[":pid"] = problem_id
        if language:
            update_expr += ", #lang = if_not_exists(#lang, :lang)"
            expr_vals[":lang"] = language
        names = {"#st": "status"}
        if language:
            names["#lang"] = "language"
        table.update_item(
            Key={"submission_id": submission_id},
            UpdateExpression=update_expr,
            ExpressionAttributeNames=names,
            ExpressionAttributeValues=expr_vals,
        )
        return True
    except Exception as exc:
        print(f"[WARN] Direct DynamoDB verdict update failed ({submission_id}): {exc!r}", flush=True)
        return False


def _load_testcases_from_keys(
    s3_client: Any, assets_bucket: str, testcase_keys: List[List[str]]
) -> List[Dict[str, str]]:
    """Fetch explicit (in_key, out_key) pairs via s3:GetObject without ListBucket."""
    testcases: List[Dict[str, str]] = []
    for pair in testcase_keys:
        if len(pair) != 2:
            continue
        in_key, out_key = pair[0], pair[1]
        inp = s3_client.get_object(Bucket=assets_bucket, Key=in_key)["Body"].read().decode("utf-8")
        exp = s3_client.get_object(Bucket=assets_bucket, Key=out_key)["Body"].read().decode("utf-8")
        testcases.append({"tc_id": Path(in_key).stem, "input": inp, "expected": exp})
    return testcases


def _process_job_payload(
    s3_client: Any,
    job: Dict[str, Any],
    default_logs_bucket: str = "",
    context: Any = None,
    ddb_table: Optional[Any] = None,
) -> None:
    if job.get("force_failure"):
        raise RuntimeError("관리자 장애 주입(Poison-Pill): 강제 채점기 크래시 시뮬레이션")

    submission_id = job["submission_id"]
    problem_id = job["problem_id"]
    code = job["code"]
    user_id = int(job.get("user_id", 1))
    nickname = job.get("nickname", "unknown")
    language = job.get("language", "python")
    assets_bucket = job.get("assets_bucket", "")
    logs_bucket = job.get("logs_bucket") or default_logs_bucket
    result_key = job.get("result_key") or f"results/{submission_id}.json"
    testcase_keys = job.get("testcase_keys") or []
    table = ddb_table if ddb_table is not None else _default_ddb_table(str(job.get("ddb_table") or os.environ.get("DDB_TABLE", "")))

    rem_ms = _remaining_ms(context)
    if rem_ms is not None and rem_ms < MIN_REMAINING_MS:
        verdict: Dict[str, Any] = {
            "status": "SYSTEM_ERROR",
            "message": "채점 워커 실행 제한 시간이 임박하여 안전 종료되었습니다.",
            "passed": 0,
            "total": len(testcase_keys),
            "max_time_ms": 0,
            "results": [],
        }
    else:
        testcases = (
            _load_testcases_from_keys(s3_client, assets_bucket, testcase_keys)
            if assets_bucket and testcase_keys
            else []
        )
        if not testcases:
            verdict = {
                "status": "RUNTIME_ERROR",
                "message": f"문제 {problem_id}의 테스트케이스를 찾을 수 없습니다.",
                "passed": 0,
                "total": 0,
                "max_time_ms": 0,
                "results": [],
            }
        else:
            verdict = sandbox.evaluate_submission(code, testcases, timeout_sec=3.0)

    now = datetime.now(timezone.utc)
    judged_at = now.isoformat()

    print(
        json.dumps(
            {
                "event": "JUDGE_VERDICT",
                "submission_id": submission_id,
                "user_id": user_id,
                "nickname": nickname,
                "problem_id": problem_id,
                "language": language,
                "status": verdict["status"],
                "max_time_ms": int(verdict["max_time_ms"]),
            },
            ensure_ascii=False,
        ),
        flush=True,
    )

    if logs_bucket:
        archive_key = f"submissions/{now:%Y/%m/%d}/{submission_id}.json"
        archive_payload = {
            "submission_id": submission_id,
            "user_id": user_id,
            "nickname": nickname,
            "problem_id": problem_id,
            "language": language,
            "judged_at": judged_at,
            "verdict": verdict,
            "code": code,
        }
        s3_client.put_object(
            Bucket=logs_bucket,
            Key=archive_key,
            Body=json.dumps(archive_payload, ensure_ascii=False).encode("utf-8"),
            ContentType="application/json",
        )

    wrote_ddb = _persist_verdict_to_ddb(
        table,
        submission_id=submission_id,
        verdict=verdict,
        judged_at=judged_at,
        user_id=user_id,
        problem_id=problem_id,
        language=language,
    )
    # Fallback to S3 results/ only when DynamoDB direct write is unconfigured or unavailable.
    if not wrote_ddb and logs_bucket:
        result_payload = {
            "submission_id": submission_id,
            "user_id": user_id,
            "nickname": nickname,
            "problem_id": problem_id,
            "language": language,
            "judged_at": judged_at,
            "verdict": verdict,
        }
        s3_client.put_object(
            Bucket=logs_bucket,
            Key=result_key,
            Body=json.dumps(result_payload, ensure_ascii=False).encode("utf-8"),
            ContentType="application/json",
        )

    # Best-effort EventBridge SOAR signal when malicious/forbidden code is blocked.
    if verdict["status"] == "SECURITY_BLOCKED" and os.environ.get("EVENT_BUS_NAME"):
        try:
            import boto3  # type: ignore

            boto3.client("events").put_events(
                Entries=[
                    {
                        "EventBusName": os.environ["EVENT_BUS_NAME"],
                        "Source": "online-judge.security",
                        "DetailType": "SecurityBlockedSubmission",
                        "Detail": json.dumps(
                            {
                                "submission_id": submission_id,
                                "user_id": user_id,
                                "nickname": nickname,
                                "problem_id": problem_id,
                                "language": language,
                            },
                            ensure_ascii=False,
                        ),
                    }
                ]
            )
        except Exception as eb_exc:
            print(f"[WARN] EventBridge PutEvents skipped: {eb_exc!r}", flush=True)


def _process_job(
    s3_client: Any,
    bucket: str,
    key: str,
    context: Any = None,
    ddb_table: Optional[Any] = None,
) -> None:
    raw_job = s3_client.get_object(Bucket=bucket, Key=key)["Body"].read().decode("utf-8")
    _process_job_payload(s3_client, json.loads(raw_job), default_logs_bucket=bucket, context=context, ddb_table=ddb_table)


def lambda_handler(
    event: Dict[str, Any],
    context: Any = None,
    s3_client: Optional[Any] = None,
    ddb_table: Optional[Any] = None,
) -> Dict[str, Any]:
    """Process direct synchronous 'run'/'evaluate' calls, SQS queue messages, or S3 fallback events."""
    if event.get("mode") == "run":
        return sandbox.run_custom_input(
            str(event.get("code") or ""),
            str(event.get("custom_input") or ""),
            timeout_sec=float(event.get("timeout_sec") or 3.0),
        )
    if event.get("mode") == "evaluate":
        return sandbox.evaluate_submission(
            str(event.get("code") or ""),
            list(event.get("testcases") or []),
            timeout_sec=float(event.get("timeout_sec") or 3.0),
        )
    client = s3_client if s3_client is not None else _default_s3()
    processed = 0
    for record in event.get("Records", []):
        if record.get("eventSource") == "aws:sqs" or "body" in record:
            raw_body = record.get("body", "")
            job_meta: Dict[str, Any] = {}
            try:
                job_meta = json.loads(raw_body)
                _process_job_payload(client, job_meta, context=context, ddb_table=ddb_table)
            except Exception as exc:
                receive_count = int((record.get("attributes") or {}).get("ApproximateReceiveCount", "2"))
                if receive_count >= 2:
                    table = ddb_table if ddb_table is not None else _default_ddb_table(
                        str(job_meta.get("ddb_table") or os.environ.get("DDB_TABLE", ""))
                    )
                    _write_failure_result(
                        client,
                        str(job_meta.get("logs_bucket") or ""),
                        str(job_meta.get("submission_id") or record.get("messageId") or "unknown"),
                        exc,
                        ddb_table=table,
                    )
                raise  # let SQS retry once, then route to DLQ + trigger JudgeDlqAlarm / LambdaErrorAlarm
            processed += 1
            continue

        s3_info = record.get("s3", {})
        bucket = s3_info.get("bucket", {}).get("name", "")
        raw_key = s3_info.get("object", {}).get("key", "")
        key = unquote_plus(raw_key)
        if not bucket or not key.startswith("jobs/") or not key.endswith(".json"):
            continue
        try:
            _process_job(client, bucket, key, context=context, ddb_table=ddb_table)
        except Exception as exc:
            _write_failure_result(client, bucket, Path(key).stem, exc, ddb_table=ddb_table)
            raise  # keep Lambda Errors metric -> LambdaErrorAlarm -> SNS
        processed += 1
    return {"processed": processed}


def _write_failure_result(
    s3_client: Any,
    bucket: str,
    submission_id: str,
    exc: Exception,
    ddb_table: Optional[Any] = None,
) -> None:
    """Best-effort SYSTEM_ERROR verdict so the user's poll ends instead of staying PENDING forever."""
    print(json.dumps({"event": "JUDGE_FAILURE", "submission_id": submission_id, "error": repr(exc)[:500]}), flush=True)
    verdict = {
        "status": "SYSTEM_ERROR",
        "message": "채점 서버 내부 오류가 발생했습니다. 잠시 후 다시 제출해 주세요.",
        "passed": 0,
        "total": 0,
        "max_time_ms": 0,
        "results": [],
    }
    judged_at = datetime.now(timezone.utc).isoformat()
    wrote_ddb = _persist_verdict_to_ddb(ddb_table, submission_id=submission_id, verdict=verdict, judged_at=judged_at)
    if wrote_ddb or not bucket:
        return
    try:
        s3_client.put_object(
            Bucket=bucket,
            Key=f"results/{submission_id}.json",
            Body=json.dumps(
                {"submission_id": submission_id, "judged_at": judged_at, "verdict": verdict},
                ensure_ascii=False,
            ).encode("utf-8"),
            ContentType="application/json",
        )
    except Exception as put_exc:
        print(f"[ERROR] Failed to write SYSTEM_ERROR result for {submission_id}: {put_exc!r}", flush=True)

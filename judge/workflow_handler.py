"""Problem Verification Run Lambda (format check -> reference judge -> publish/quarantine)."""

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from judge import sandbox
except ImportError:
    import sandbox


def _record_verification_outcome(
    ddb_table: Optional[Any],
    problem_id: str,
    verification_id: str,
    problem_status: str,
    verdict: Dict[str, Any],
) -> None:
    table_name = os.environ.get("DDB_TABLE", "")
    table = ddb_table
    if table is None and table_name:
        import boto3  # type: ignore

        table = boto3.resource("dynamodb").Table(table_name)
    if table is None or not problem_id:
        return
    now = int(time.time())
    judged_at = datetime.now(timezone.utc).isoformat()
    try:
        table.put_item(
            Item={
                "submission_id": f"probver#{problem_id}",
                "problem_id": problem_id,
                "verification_id": verification_id,
                "problem_status": problem_status,
                "verdict_status": str(verdict.get("status") or "SYSTEM_ERROR"),
                "passed_count": int(verdict.get("passed", 0)),
                "total_count": int(verdict.get("total", 0)),
                "max_time_ms": int(verdict.get("max_time_ms", 0)),
                "message": str(verdict.get("message") or ""),
                "updated_at": judged_at,
                "rds_synced": False,
                "expires_at": now + 86400,
            }
        )
        if verification_id:
            table.put_item(
                Item={
                    "submission_id": verification_id,
                    "is_verification": True,
                    "problem_id": problem_id,
                    "problem_status": problem_status,
                    "status": str(verdict.get("status") or "SYSTEM_ERROR"),
                    "passed_count": int(verdict.get("passed", 0)),
                    "total_count": int(verdict.get("total", 0)),
                    "max_time_ms": int(verdict.get("max_time_ms", 0)),
                    "verdict_detail": json.dumps(verdict.get("results", []), ensure_ascii=False),
                    "message": str(verdict.get("message") or ""),
                    "judged_at": judged_at,
                    "rds_synced": True,  # Verification Runs never pollute contestant submissions table.
                    "expires_at": now + 86400,
                }
            )
    except Exception as exc:
        print(f"[WARN] Verification DynamoDB record failed for {problem_id}: {exc!r}", flush=True)


def lambda_handler(
    event: Dict[str, Any],
    _context: Any = None,
    s3_client: Optional[Any] = None,
    sns_client: Optional[Any] = None,
    lambda_client: Optional[Any] = None,
    ddb_table: Optional[Any] = None,
) -> Dict[str, Any]:
    action = str(event.get("action") or "validate_format")
    problem_id = str(event.get("problem_id") or "")
    verification_id = str(event.get("verification_id") or "")
    assets_bucket = str(event.get("assets_bucket") or os.environ.get("ASSETS_BUCKET", ""))
    s3 = s3_client or _boto_client("s3")

    if action == "validate_problem":
        try:
            fmt = lambda_handler(
                {"action": "validate_format", "problem_id": problem_id, "assets_bucket": assets_bucket},
                s3_client=s3,
            )
            ref = lambda_handler(
                {
                    "action": "run_reference",
                    "problem_id": problem_id,
                    "assets_bucket": assets_bucket,
                    "reference_code": event.get("reference_code") or "",
                    "reference_language": event.get("reference_language") or "python",
                    "testcase_keys": fmt["testcase_keys"],
                },
                s3_client=s3,
                lambda_client=lambda_client,
            )
            return lambda_handler(
                {"action": "finalize", "problem_id": problem_id, "verification_id": verification_id, **ref},
                s3_client=s3,
                sns_client=sns_client,
                ddb_table=ddb_table,
            )
        except Exception as exc:
            return lambda_handler(
                {"action": "quarantine", "problem_id": problem_id, "verification_id": verification_id, "error": str(exc)},
                s3_client=s3,
                sns_client=sns_client,
                ddb_table=ddb_table,
            )

    if action == "validate_format":
        pairs = _list_pairs(s3, assets_bucket, problem_id)
        if not pairs:
            raise ValueError(f"문제 {problem_id}의 유효한 .in/.out 테스트케이스 쌍이 없습니다.")
        return {"problem_id": problem_id, "testcase_count": len(pairs), "testcase_keys": pairs, "valid": True}

    if action == "run_reference":
        code = str(event.get("reference_code") or "")
        lang = str(event.get("reference_language") or "python")
        pairs = event.get("testcase_keys") or _list_pairs(s3, assets_bucket, problem_id)
        testcases: List[Dict[str, str]] = []
        for in_key, out_key in pairs:
            testcases.append({
                "tc_id": Path(in_key).stem,
                "input": s3.get_object(Bucket=assets_bucket, Key=in_key)["Body"].read().decode("utf-8"),
                "expected": s3.get_object(Bucket=assets_bucket, Key=out_key)["Body"].read().decode("utf-8"),
            })
        if lang == "javascript":
            js_fn = os.environ.get("JUDGE_JS_FN", "")
            if not js_fn:
                raise ValueError("JUDGE_JS_FN 환경변수가 설정되지 않았습니다.")
            lam = lambda_client or _boto_client("lambda")
            resp = lam.invoke(
                FunctionName=js_fn,
                InvocationType="RequestResponse",
                Payload=json.dumps({"mode": "evaluate", "code": code, "testcases": testcases, "timeout_sec": 3.0}).encode("utf-8"),
            )
            verdict = json.loads(resp["Payload"].read().decode("utf-8"))
        else:
            verdict = sandbox.evaluate_submission(code, testcases, timeout_sec=3.0)
        return {
            "problem_id": problem_id,
            "language": lang,
            "status": verdict["status"],
            "passed": verdict.get("passed", 0),
            "total": verdict.get("total", len(testcases)),
            "max_time_ms": verdict.get("max_time_ms", 0),
            "message": verdict.get("message", ""),
            "results": verdict.get("results", []),
            "ok": verdict["status"] == "ACCEPTED",
        }

    if action in ("finalize", "quarantine"):
        ok = False if action == "quarantine" else bool(event.get("ok"))
        problem_status = "PUBLISHED" if ok else "QUARANTINED"
        verdict_summary = {
            "status": str(event.get("status") or ("ACCEPTED" if ok else "SYSTEM_ERROR")),
            "passed": int(event.get("passed", 0)),
            "total": int(event.get("total", 0)),
            "max_time_ms": int(event.get("max_time_ms", 0)),
            "message": str(
                event.get("message")
                or ("레퍼런스 검증 통과 (문제 공개 완료)" if ok else f"출제 검증 실패로 격리(QUARANTINED): {event.get('error', '')}")
            ),
            "results": event.get("results", []),
        }
        _record_verification_outcome(ddb_table, problem_id, verification_id, problem_status, verdict_summary)

        topic_arn = os.environ.get("SNS_TOPIC_ARN", "")
        if topic_arn and not ok:
            sns = sns_client or _boto_client("sns")
            sns.publish(
                TopicArn=topic_arn,
                Subject=f"[OnlineJudge] 문제 검증 실패 및 격리 ({problem_id})",
                Message=f"문제 {problem_id}의 Verification Run이 실패하여 QUARANTINED 상태로 격리되었습니다: {json.dumps(event, ensure_ascii=False)}",
            )
        print(
            json.dumps({"event": "PROBLEM_WORKFLOW_FINALIZED", "problem_id": problem_id, "ok": ok, "problem_status": problem_status}),
            flush=True,
        )
        return {"problem_id": problem_id, "published": ok, "problem_status": problem_status}

    raise ValueError(f"Unknown workflow action: {action}")


def _list_pairs(s3: Any, bucket: str, problem_id: str) -> List[List[str]]:
    resp = s3.list_objects_v2(Bucket=bucket, Prefix=f"testcases/{problem_id}/")
    keys = [o["Key"] for o in resp.get("Contents", []) if not Path(o["Key"]).name.startswith(".")]
    key_set = set(keys)
    pairs: List[List[str]] = []
    for k in sorted(k for k in keys if k.endswith(".in")):
        out_k = k[:-3] + ".out"
        if out_k in key_set:
            pairs.append([k, out_k])
    return pairs


def _boto_client(service: str) -> Any:
    import boto3  # type: ignore

    return boto3.client(service)

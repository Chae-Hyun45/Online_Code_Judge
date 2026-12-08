"""Submission queue/status store: direct DynamoDB verdict sync, RDS deferred sync, Verification Runs, and DLQ recovery."""

import json
import os
import subprocess
import threading
import time
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

from backend.db import Database, DatabaseUnavailableError

SUPPORTED_LANGUAGES = ("python", "javascript")
JS_SANDBOX_SCRIPT = Path(__file__).resolve().parent.parent / "judge_js" / "sandbox.js"

# Lambda CloudWatch Logs MetricFilters already emit SubmissionCount, AcceptedCount,
# TimeoutCount, and SecurityBlockedCount. EC2 only emits complementary metrics to avoid double-counting.
COMPLEMENTARY_VERDICT_METRICS = {
    "WRONG_ANSWER": "WrongAnswerCount",
    "RUNTIME_ERROR": "RuntimeErrorCount",
}
RATE_KEY_PREFIX = "ratelimit#"
COOLDOWN_KEY_PREFIX = "cooldown#"
PROBVER_KEY_PREFIX = "probver#"
INTERNAL_KEY_PREFIXES = (RATE_KEY_PREFIX, COOLDOWN_KEY_PREFIX, "secviol#", PROBVER_KEY_PREFIX)


def _normalize_value(val: Any) -> Any:
    if isinstance(val, Decimal):
        return int(val) if val % 1 == 0 else float(val)
    if isinstance(val, list):
        return [_normalize_value(x) for x in val]
    if isinstance(val, dict):
        return {k: _normalize_value(v) for k, v in val.items()}
    return val


def _error_code(exc: Exception) -> str:
    resp = getattr(exc, "response", None)
    if isinstance(resp, dict):
        return str(resp.get("Error", {}).get("Code", ""))
    return type(exc).__name__


def _is_access_denied(exc: Exception) -> bool:
    return _error_code(exc) in ("AccessDeniedException", "AccessDenied", "UnauthorizedOperation")


def _suggested_poll_ms(backlog: int) -> int:
    if backlog <= 4:
        return 1000
    if backlog <= 12:
        return 2000
    return 4000


def _retry_transient(fn: Any, attempts: int = 3, base_delay: float = 0.2) -> Any:
    """Retry transient AWS/network errors with short exponential backoff; never retry AccessDenied."""
    last_exc: Optional[Exception] = None
    for idx in range(attempts):
        try:
            return fn()
        except Exception as exc:
            if _is_access_denied(exc) or _error_code(exc) in (
                "ConditionalCheckFailedException",
                "NoSuchKey",
                "404",
                "NotFound",
            ):
                raise
            last_exc = exc
            if idx + 1 < attempts:
                time.sleep(base_delay * (2**idx))
    assert last_exc is not None
    raise last_exc


class DynamoSubmissionStore:
    """AWS DynamoDB store; dispatches SQS jobs, syncs direct Judge DDB verdicts to RDS, and manages DLQ."""

    def __init__(
        self,
        table_name: str,
        region: Optional[str] = None,
        db: Optional[Database] = None,
        assets_bucket: str = "",
        logs_bucket: str = "",
        sqs_python_queue_url: str = "",
        sqs_js_queue_url: str = "",
        dlq_url: str = "",
        sns_topic_arn: str = "",
        enable_direct_sns: bool = False,
        enable_bg_reconcile: bool = False,
        bg_poll_interval_sec: float = 2.0,
        bg_max_wait_sec: float = 25.0,
        cw_namespace: str = "OnlineJudge",
        ddb_table: Optional[Any] = None,
        s3_client: Optional[Any] = None,
        sqs_client: Optional[Any] = None,
        cw_client: Optional[Any] = None,
        sns_client: Optional[Any] = None,
    ) -> None:
        self._table_name = table_name
        self._region = region
        self._db = db
        self._assets_bucket = assets_bucket
        self._logs_bucket = logs_bucket
        self._sqs_queues = {
            "python": sqs_python_queue_url,
            "javascript": sqs_js_queue_url,
        }
        self._dlq_url = dlq_url
        self._sns_topic_arn = sns_topic_arn
        self._enable_direct_sns = enable_direct_sns
        self._enable_bg_reconcile = enable_bg_reconcile
        self._bg_poll_interval_sec = bg_poll_interval_sec
        self._bg_max_wait_sec = bg_max_wait_sec
        self._cw_namespace = cw_namespace
        self.ddb_mode = "active"
        self._table = ddb_table
        self._s3 = s3_client
        self._sqs = sqs_client
        self._cw = cw_client
        self._sns = sns_client
        self._q_cache_lock = threading.Lock()
        self._q_cache_at = 0.0
        self._q_cache_val: Optional[Dict[str, Any]] = None

    def _get_table(self) -> Any:
        if self._table is None:
            import boto3  # type: ignore

            ddb = (
                boto3.resource("dynamodb", region_name=self._region)
                if self._region
                else boto3.resource("dynamodb")
            )
            self._table = ddb.Table(self._table_name)
        return self._table

    def _get_client(self, attr: str, service: str) -> Any:
        client = getattr(self, attr)
        if client is None:
            import boto3  # type: ignore

            client = (
                boto3.client(service, region_name=self._region)
                if self._region
                else boto3.client(service)
            )
            setattr(self, attr, client)
        return client

    def _list_testcase_keys(self, problem_id: str) -> List[List[str]]:
        s3 = self._get_client("_s3", "s3")
        prefix = f"testcases/{problem_id}/"
        resp = s3.list_objects_v2(Bucket=self._assets_bucket, Prefix=prefix)
        keys = [
            obj["Key"]
            for obj in resp.get("Contents", [])
            if not Path(obj["Key"]).name.startswith(".")
        ]
        in_keys = sorted(
            [k for k in keys if k.endswith(".in")],
            key=lambda k: (
                int(Path(k).stem) if Path(k).stem.isdigit() else 999999,
                Path(k).stem,
            ),
        )
        key_set = set(keys)
        pairs: List[List[str]] = []
        for in_key in in_keys:
            out_key = in_key[:-3] + ".out"
            if out_key in key_set:
                pairs.append([in_key, out_key])
        return pairs

    def save_testcases(self, problem_id: str, testcases: List[Dict[str, str]]) -> None:
        """Upload to the versioned Assets bucket; Lambda later reads these exact keys."""
        s3 = self._get_client("_s3", "s3")
        for idx, tc in enumerate(testcases, start=1):
            for ext, body in (("in", tc["input"]), ("out", tc["output"])):
                s3.put_object(
                    Bucket=self._assets_bucket,
                    Key=f"testcases/{problem_id}/{idx}.{ext}",
                    Body=body.encode("utf-8"),
                    ContentType="text/plain",
                )

    def get_queue_metrics(self) -> Dict[str, Any]:
        now = time.monotonic()
        with self._q_cache_lock:
            if self._q_cache_val is not None and (now - self._q_cache_at) < 2.0:
                return dict(self._q_cache_val)

        out: Dict[str, Any] = {
            "python": {"visible": 0, "inflight": 0},
            "javascript": {"visible": 0, "inflight": 0},
            "dlq": {"visible": 0},
            "total_backlog": 0,
            "suggested_poll_ms": 1000,
        }
        has_any_url = bool(self._sqs_queues["python"] or self._sqs_queues["javascript"] or self._dlq_url)
        if has_any_url:
            sqs = self._get_client("_sqs", "sqs")
            for name, url in (
                ("python", self._sqs_queues["python"]),
                ("javascript", self._sqs_queues["javascript"]),
                ("dlq", self._dlq_url),
            ):
                if not url:
                    continue
                try:
                    attrs = sqs.get_queue_attributes(
                        QueueUrl=url,
                        AttributeNames=["ApproximateNumberOfMessages", "ApproximateNumberOfMessagesNotVisible"],
                    ).get("Attributes", {})
                    vis = int(attrs.get("ApproximateNumberOfMessages", 0))
                    inf = int(attrs.get("ApproximateNumberOfMessagesNotVisible", 0))
                    if name == "dlq":
                        out["dlq"] = {"visible": vis}
                    else:
                        out[name] = {"visible": vis, "inflight": inf}
                except Exception:
                    pass
        backlog = (
            out["python"]["visible"]
            + out["python"]["inflight"]
            + out["javascript"]["visible"]
            + out["javascript"]["inflight"]
        )
        out["total_backlog"] = backlog
        out["suggested_poll_ms"] = _suggested_poll_ms(backlog)
        with self._q_cache_lock:
            self._q_cache_at = now
            self._q_cache_val = out
        return dict(out)

    def put_pending(
        self,
        submission_id: str,
        user_id: int,
        nickname: str,
        problem_id: str,
        code: str,
        language: str = "python",
        force_failure: bool = False,
    ) -> None:
        lang = language if language in SUPPORTED_LANGUAGES else "python"
        now = int(time.time())
        item_doc = {
            "submission_id": submission_id,
            "user_id": int(user_id),
            "nickname": nickname,
            "problem_id": problem_id,
            "language": lang,
            "code": code,
            "status": "PENDING",
            "passed_count": 0,
            "total_count": 0,
            "max_time_ms": 0,
            "message": "채점 대기 중...",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "expires_at": now + 86400,
        }
        try:
            _retry_transient(lambda: self._get_table().put_item(Item=item_doc))
        except Exception as exc:
            if not _is_access_denied(exc):
                raise
            self.ddb_mode = "rds-fallback"
            print(f"[WARN] DynamoDB put_item skipped ({_error_code(exc)}); using RDS fallback")
            if self._db is not None:
                try:
                    self._db.insert_submission(
                        submission_id=submission_id,
                        user_id=int(user_id),
                        problem_id=problem_id,
                        status="PENDING",
                        passed_count=0,
                        total_count=0,
                        max_time_ms=0,
                        message="채점 대기 중...",
                        code=code,
                        language=lang,
                    )
                except DatabaseUnavailableError:
                    pass
        if self._logs_bucket and self._assets_bucket:
            job_payload: Dict[str, Any] = {
                "submission_id": submission_id,
                "user_id": int(user_id),
                "nickname": nickname,
                "problem_id": problem_id,
                "language": lang,
                "code": code,
                "ddb_table": self._table_name,
                "assets_bucket": self._assets_bucket,
                "logs_bucket": self._logs_bucket,
                "testcase_keys": self._list_testcase_keys(problem_id),
                "result_key": f"results/{submission_id}.json",
            }
            if force_failure:
                job_payload["force_failure"] = True
            encoded_job = json.dumps(job_payload, ensure_ascii=False)
            queue_url = self._sqs_queues.get(lang, "")
            if queue_url:
                _retry_transient(
                    lambda: self._get_client("_sqs", "sqs").send_message(
                        QueueUrl=queue_url,
                        MessageBody=encoded_job,
                    )
                )
            else:
                _retry_transient(
                    lambda: self._get_client("_s3", "s3").put_object(
                        Bucket=self._logs_bucket,
                        Key=f"jobs/{lang}/{submission_id}.json",
                        Body=encoded_job.encode("utf-8"),
                        ContentType="application/json",
                    )
                )
            if self._enable_bg_reconcile:
                self._spawn_background_reconcile(submission_id)

    def put_pending_verification(
        self,
        verification_id: str,
        user_id: int,
        problem_id: str,
        language: str = "python",
    ) -> None:
        """Create a PENDING Verification Run record without touching contestant submissions."""
        now = int(time.time())
        try:
            self._get_table().put_item(
                Item={
                    "submission_id": verification_id,
                    "is_verification": True,
                    "user_id": int(user_id),
                    "problem_id": problem_id,
                    "language": language,
                    "status": "PENDING",
                    "passed_count": 0,
                    "total_count": 0,
                    "max_time_ms": 0,
                    "message": "출제 레퍼런스 검증(Verification Run Lambda) 진행 중...",
                    "rds_synced": True,
                    "expires_at": now + 86400,
                }
            )
        except Exception as exc:
            print(f"[WARN] Verification pending item write skipped: {exc}")

    def sync_problem_verifications(self, problem_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Sync finalized Verification Run outcomes from DynamoDB into RDS problems.status."""
        if self._db is None:
            return []
        synced: List[Dict[str, Any]] = []
        table = self._get_table()
        target_ids: List[str] = []
        if problem_id:
            target_ids = [problem_id]
        else:
            try:
                all_probs = self._db.list_problems_with_stats(include_unpublished=True)
                target_ids = [str(p["id"]) for p in all_probs if p.get("status") == "VALIDATING"]
            except Exception:
                return []

        for pid in target_ids:
            try:
                item = table.get_item(Key={"submission_id": f"{PROBVER_KEY_PREFIX}{pid}"}).get("Item")
            except Exception:
                continue
            if not item:
                continue
            new_status = str(item.get("problem_status") or "")
            if new_status in ("PUBLISHED", "QUARANTINED"):
                try:
                    self._db.update_problem_status(pid, new_status)
                    synced.append({"problem_id": pid, "status": new_status})
                except DatabaseUnavailableError:
                    pass
        return synced

    def _spawn_background_reconcile(self, submission_id: str) -> None:
        """Optional legacy S3 background poller when direct Lambda->DDB writes are disabled."""
        def _worker() -> None:
            deadline = time.monotonic() + self._bg_max_wait_sec
            while time.monotonic() < deadline:
                time.sleep(self._bg_poll_interval_sec)
                try:
                    status = self.get_status(submission_id)
                    if status is not None and status.get("status") != "PENDING":
                        return
                except Exception as exc:
                    print(f"[WARN] Background reconcile error for {submission_id}: {exc}")
                    return

        threading.Thread(target=_worker, daemon=True).start()

    @staticmethod
    def _format_item(item: Dict[str, Any]) -> Dict[str, Any]:
        clean = _normalize_value(item)
        raw_detail = clean.get("verdict_detail") or "[]"
        try:
            results = json.loads(raw_detail) if isinstance(raw_detail, str) else raw_detail
        except json.JSONDecodeError:
            results = []
        out = {
            "submission_id": clean["submission_id"],
            "user_id": int(clean["user_id"]) if clean.get("user_id") is not None else None,
            "problem_id": clean.get("problem_id", ""),
            "language": str(clean.get("language") or "python"),
            "status": clean["status"],
            "passed_count": int(clean.get("passed_count", 0)),
            "total_count": int(clean.get("total_count", 0)),
            "max_time_ms": int(clean.get("max_time_ms", 0)),
            "message": clean.get("message", ""),
            "results": results,
            "judged_at": clean.get("judged_at"),
            "rds_synced": bool(clean.get("rds_synced", True)),
        }
        if clean.get("is_verification"):
            out["is_verification"] = True
            out["problem_status"] = clean.get("problem_status")
        if clean.get("dlq_quarantined"):
            out["dlq_quarantined"] = True
        return out

    def _publish_metrics(self, verdict: Dict[str, Any]) -> None:
        metric_data = [
            {
                "MetricName": "JudgeDurationMs",
                "Value": float(verdict.get("max_time_ms", 0)),
                "Unit": "Milliseconds",
            },
        ]
        verdict_metric = COMPLEMENTARY_VERDICT_METRICS.get(verdict["status"])
        if verdict_metric:
            metric_data.append({"MetricName": verdict_metric, "Value": 1, "Unit": "Count"})
        try:
            self._get_client("_cw", "cloudwatch").put_metric_data(
                Namespace=self._cw_namespace, MetricData=metric_data
            )
        except Exception as exc:
            print(f"[WARN] CloudWatch metric publish failed: {exc}")

    def _notify_sns_if_needed(
        self,
        submission_id: str,
        nickname: str,
        problem_id: str,
        code: str,
        verdict: Dict[str, Any],
        judged_at: str,
    ) -> None:
        if not self._enable_direct_sns or not self._sns_topic_arn:
            return
        if verdict["status"] not in ("SECURITY_BLOCKED", "TIME_LIMIT_EXCEEDED"):
            return
        subject = f"[OnlineJudge Alert] {verdict['status']} - {problem_id} ({nickname})"[:100]
        body = "\n".join(
            [
                "[Online Code Judge 보안/실행 경보]",
                f"- 시간(UTC): {judged_at}",
                f"- 제출 ID: {submission_id}",
                f"- 사용자: {nickname}",
                f"- 문제 ID: {problem_id}",
                f"- 판정 상태: {verdict['status']}",
                f"- 사유: {verdict['message']}",
                "",
                "[제출 코드 발췌]",
                code[:800],
            ]
        )
        try:
            self._get_client("_sns", "sns").publish(
                TopicArn=self._sns_topic_arn, Subject=subject, Message=body
            )
        except Exception as exc:
            print(f"[WARN] SNS publish failed: {exc}")

    def _sync_finalized_ddb_item_to_rds(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Idempotently sync a Judge-finalized DynamoDB item into RDS; survives RDS outages."""
        clean = _normalize_value(item)
        if clean.get("is_verification"):
            if clean.get("problem_id") and clean.get("problem_status") in ("PUBLISHED", "QUARANTINED") and self._db is not None:
                try:
                    self._db.update_problem_status(str(clean["problem_id"]), str(clean["problem_status"]))
                except DatabaseUnavailableError:
                    pass
            return self._format_item(clean)

        # Only items explicitly marked rds_synced=False require deferred RDS sync.
        if clean.get("rds_synced", True) is not False:
            return self._format_item(clean)

        submission_id = str(clean["submission_id"])
        user_id = int(clean.get("user_id") or 1)
        nickname = str(clean.get("nickname") or "unknown")
        problem_id = str(clean.get("problem_id") or "")
        language = str(clean.get("language") or "python")
        code = str(clean.get("code") or "")
        judged_at = str(clean.get("judged_at") or datetime.now(timezone.utc).isoformat())
        verdict_summary = {
            "status": clean["status"],
            "passed": int(clean.get("passed_count", 0)),
            "total": int(clean.get("total_count", 0)),
            "max_time_ms": int(clean.get("max_time_ms", 0)),
            "message": str(clean.get("message", "")),
        }

        if self._db is not None and problem_id:
            try:
                self._db.insert_submission(
                    submission_id=submission_id,
                    user_id=user_id,
                    problem_id=problem_id,
                    status=verdict_summary["status"],
                    passed_count=verdict_summary["passed"],
                    total_count=verdict_summary["total"],
                    max_time_ms=verdict_summary["max_time_ms"],
                    message=verdict_summary["message"],
                    code=code,
                    language=language,
                )
            except Exception as exc:
                print(f"[WARN] Deferred RDS sync postponed for {submission_id}: {exc}")
                return self._format_item(clean)

        won_claim = True
        try:
            self._get_table().update_item(
                Key={"submission_id": submission_id},
                UpdateExpression="SET rds_synced = :true",
                ConditionExpression="attribute_not_exists(rds_synced) OR rds_synced = :false",
                ExpressionAttributeNames={},
                ExpressionAttributeValues={":true": True, ":false": False},
            )
        except Exception as exc:
            if _error_code(exc) == "ConditionalCheckFailedException":
                won_claim = False
            else:
                # Minimal test doubles may not support partial SET expressions; fall back gracefully.
                clean["rds_synced"] = True

        if won_claim:
            self._publish_metrics(verdict_summary)
            self._notify_sns_if_needed(submission_id, nickname, problem_id, code, verdict_summary, judged_at)
        clean["rds_synced"] = True
        return self._format_item(clean)

    def sync_unsynced_to_rds(self) -> int:
        """Replay finalized DynamoDB Submissions whose RDS write failed during Degraded Mode."""
        if self._db is None:
            return 0
        scan_fn = getattr(self._get_table(), "scan", None)
        if not callable(scan_fn):
            return 0
        synced = 0
        try:
            items = scan_fn().get("Items", [])
        except Exception:
            return 0
        for item in items:
            sid = str(item.get("submission_id") or "")
            if not sid or sid.startswith(INTERNAL_KEY_PREFIXES) or item.get("is_verification"):
                continue
            if item.get("status") != "PENDING" and item.get("rds_synced") is False:
                res = self._sync_finalized_ddb_item_to_rds(item)
                if res.get("rds_synced"):
                    synced += 1
        return synced

    def _reconcile_s3_result(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback reconciliation when Judge ran without direct DynamoDB access (S3-only mode)."""
        submission_id = item["submission_id"]
        result_key = f"results/{submission_id}.json"
        s3 = self._get_client("_s3", "s3")
        try:
            raw = s3.get_object(Bucket=self._logs_bucket, Key=result_key)["Body"].read().decode("utf-8")
        except Exception as exc:
            if _error_code(exc) in ("NoSuchKey", "404", "NotFound"):
                out = self._format_item(item)
                q = self.get_queue_metrics()
                out["queue_depth"] = q["total_backlog"]
                out["suggested_poll_ms"] = q["suggested_poll_ms"]
                return out
            raise

        payload = json.loads(raw)
        verdict = payload["verdict"]
        judged_at = payload.get("judged_at") or datetime.now(timezone.utc).isoformat()
        verdict_detail = json.dumps(verdict["results"], ensure_ascii=False)

        table = self._get_table()
        try:
            table.update_item(
                Key={"submission_id": submission_id},
                UpdateExpression=(
                    "SET #st = :st, passed_count = :pc, total_count = :tc, "
                    "max_time_ms = :mt, verdict_detail = :vd, message = :msg, judged_at = :ja"
                ),
                ConditionExpression="#st = :pending",
                ExpressionAttributeNames={"#st": "status"},
                ExpressionAttributeValues={
                    ":pending": "PENDING",
                    ":st": verdict["status"],
                    ":pc": int(verdict["passed"]),
                    ":tc": int(verdict["total"]),
                    ":mt": int(verdict["max_time_ms"]),
                    ":vd": verdict_detail,
                    ":msg": verdict["message"],
                    ":ja": judged_at,
                },
            )
        except Exception as exc:
            if _error_code(exc) == "ConditionalCheckFailedException":
                latest = table.get_item(Key={"submission_id": submission_id}).get("Item")
                return self._sync_finalized_ddb_item_to_rds(latest) if latest else self._format_item(item)
            raise

        clean = _normalize_value(item)
        user_id = int(clean.get("user_id") or payload.get("user_id") or 1)
        nickname = str(clean.get("nickname") or payload.get("nickname") or "unknown")
        problem_id = str(clean.get("problem_id") or payload.get("problem_id") or "")
        language = str(clean.get("language") or payload.get("language") or "python")
        code = str(clean.get("code") or "")

        rds_ok = True
        if self._db is not None and problem_id:
            try:
                self._db.insert_submission(
                    submission_id=submission_id,
                    user_id=user_id,
                    problem_id=problem_id,
                    status=verdict["status"],
                    passed_count=int(verdict["passed"]),
                    total_count=int(verdict["total"]),
                    max_time_ms=int(verdict["max_time_ms"]),
                    message=verdict["message"],
                    code=code,
                    language=language,
                )
            except Exception as exc:
                rds_ok = False
                print(f"[WARN] RDS persistence failed for {submission_id}: {exc}")

        if not rds_ok:
            try:
                table.update_item(
                    Key={"submission_id": submission_id},
                    UpdateExpression="SET rds_synced = :rs",
                    ExpressionAttributeNames={},
                    ExpressionAttributeValues={":rs": False},
                )
            except Exception:
                pass

        self._publish_metrics(verdict)
        self._notify_sns_if_needed(submission_id, nickname, problem_id, code, verdict, judged_at)

        return {
            "submission_id": submission_id,
            "user_id": user_id,
            "problem_id": problem_id,
            "language": language,
            "status": verdict["status"],
            "passed_count": int(verdict["passed"]),
            "total_count": int(verdict["total"]),
            "max_time_ms": int(verdict["max_time_ms"]),
            "message": verdict["message"],
            "results": verdict["results"],
            "judged_at": judged_at,
            "rds_synced": rds_ok,
        }

    def redrive_dlq(self, max_messages: int = 10) -> Dict[str, Any]:
        """Replay quarantined DLQ jobs back to their language queue after stripping poison-pill flags."""
        if not self._dlq_url:
            return {"redriven": 0, "submission_ids": []}
        sqs = self._get_client("_sqs", "sqs")
        table = self._get_table()
        redriven_ids: List[str] = []
        resp = sqs.receive_message(
            QueueUrl=self._dlq_url,
            MaxNumberOfMessages=max(1, min(int(max_messages), 10)),
            VisibilityTimeout=30,
            WaitTimeSeconds=0,
        )
        for msg in resp.get("Messages", []):
            raw_body = msg.get("Body") or msg.get("body") or ""
            receipt = msg.get("ReceiptHandle") or msg.get("receiptHandle") or ""
            try:
                job = json.loads(raw_body)
            except Exception:
                continue
            job.pop("force_failure", None)
            lang = str(job.get("language") or "python")
            target_q = self._sqs_queues.get(lang) or self._sqs_queues["python"]
            if not target_q:
                continue
            sid = str(job.get("submission_id") or "")
            if sid:
                try:
                    table.update_item(
                        Key={"submission_id": sid},
                        UpdateExpression="SET #st = :pending, message = :msg, rds_synced = :rs, dlq_quarantined = :dq",
                        ExpressionAttributeNames={"#st": "status"},
                        ExpressionAttributeValues={
                            ":pending": "PENDING",
                            ":msg": "DLQ 재처리(Redrive) 대기 중...",
                            ":rs": False,
                            ":dq": False,
                        },
                    )
                except Exception:
                    pass
            sqs.send_message(QueueUrl=target_q, MessageBody=json.dumps(job, ensure_ascii=False))
            if receipt:
                sqs.delete_message(QueueUrl=self._dlq_url, ReceiptHandle=receipt)
            if sid:
                redriven_ids.append(sid)
        with self._q_cache_lock:
            self._q_cache_val = None
        return {"redriven": len(redriven_ids), "submission_ids": redriven_ids}

    def _get_status_from_rds_and_s3(self, submission_id: str) -> Optional[Dict[str, Any]]:
        if self._logs_bucket:
            s3 = self._get_client("_s3", "s3")
            try:
                raw = (
                    s3.get_object(Bucket=self._logs_bucket, Key=f"results/{submission_id}.json")["Body"]
                    .read()
                    .decode("utf-8")
                )
                payload = json.loads(raw)
                verdict = payload["verdict"]
                judged_at = payload.get("judged_at") or datetime.now(timezone.utc).isoformat()
                row = None
                if self._db is not None:
                    try:
                        row = self._db.get_submission(submission_id)
                    except DatabaseUnavailableError:
                        row = None
                problem_id = str(payload.get("problem_id") or (row["problem_id"] if row else ""))
                language = str(payload.get("language") or (row.get("language") if row else None) or "python")
                user_id = int(payload.get("user_id") or (row["user_id"] if row else 1))
                code = row["code"] if row else ""
                if self._db is not None and (row is None or row["status"] == "PENDING") and problem_id:
                    try:
                        self._db.insert_submission(
                            submission_id=submission_id,
                            user_id=user_id,
                            problem_id=problem_id,
                            status=verdict["status"],
                            passed_count=int(verdict["passed"]),
                            total_count=int(verdict["total"]),
                            max_time_ms=int(verdict["max_time_ms"]),
                            message=verdict["message"],
                            code=code,
                            language=language,
                        )
                    except DatabaseUnavailableError:
                        pass
                return {
                    "submission_id": submission_id,
                    "user_id": user_id,
                    "problem_id": problem_id,
                    "language": language,
                    "status": verdict["status"],
                    "passed_count": int(verdict["passed"]),
                    "total_count": int(verdict["total"]),
                    "max_time_ms": int(verdict["max_time_ms"]),
                    "message": verdict["message"],
                    "results": verdict["results"],
                    "judged_at": judged_at,
                }
            except Exception as exc:
                if _error_code(exc) not in ("NoSuchKey", "404", "NotFound"):
                    raise

        if self._db is None:
            return None
        try:
            row = self._db.get_submission(submission_id)
        except DatabaseUnavailableError:
            return None
        if not row:
            return None
        return {
            "submission_id": row["submission_id"],
            "user_id": int(row["user_id"]) if row.get("user_id") is not None else None,
            "problem_id": row["problem_id"],
            "language": str(row.get("language") or "python"),
            "status": row["status"],
            "passed_count": int(row.get("passed_count", 0)),
            "total_count": int(row.get("total_count", 0)),
            "max_time_ms": int(row.get("max_time_ms", 0)),
            "message": row.get("message", ""),
            "results": [],
            "judged_at": None,
        }

    def consume_rate_token(self, user_id: int, limit: int) -> Optional[bool]:
        """Fixed 60s window counter shared by every ASG instance via one DynamoDB item."""
        window = int(time.time()) // 60
        try:
            self._get_table().update_item(
                Key={"submission_id": f"{RATE_KEY_PREFIX}{int(user_id)}#{window}"},
                UpdateExpression="ADD #hits :one SET #exp = :exp",
                ConditionExpression="attribute_not_exists(#hits) OR #hits < :limit",
                ExpressionAttributeNames={"#hits": "hits", "#exp": "expires_at"},
                ExpressionAttributeValues={":one": 1, ":limit": int(limit), ":exp": (window + 2) * 60},
            )
            return True
        except Exception as exc:
            if _error_code(exc) == "ConditionalCheckFailedException":
                return False
            print(f"[WARN] shared rate limit unavailable ({_error_code(exc)}); using per-instance limit")
            return None

    def check_user_cooldown(self, user_id: int) -> Optional[int]:
        """Return remaining SOAR Cooldown seconds if the user is temporarily suspended, else None."""
        try:
            resp = self._get_table().get_item(Key={"submission_id": f"{COOLDOWN_KEY_PREFIX}{int(user_id)}"})
        except Exception:
            return None
        item = resp.get("Item")
        if not item:
            return None
        remaining = int(item.get("expires_at", 0)) - int(time.time())
        return remaining if remaining > 0 else None

    def clear_user_limits(self, user_id: int) -> Dict[str, Any]:
        """Clear SOAR cooldown, security violation bucket, and current rate-limit counter for a user."""
        uid = int(user_id)
        now = int(time.time())
        soar_win = max(1, int(os.environ.get("SOAR_WINDOW_SEC", "120")))
        sec_bucket = now // soar_win
        rate_win = now // 60
        keys = [
            f"{COOLDOWN_KEY_PREFIX}{uid}",
            f"secviol#{uid}#{sec_bucket}",
            f"secviol#{uid}#{sec_bucket - 1}",
            f"{RATE_KEY_PREFIX}{uid}#{rate_win}",
        ]
        deleted = 0
        table = self._get_table()
        for key in keys:
            try:
                table.delete_item(Key={"submission_id": key})
                deleted += 1
            except Exception:
                pass
        return {"user_id": uid, "cleared_keys": deleted}

    def get_status(self, submission_id: str) -> Optional[Dict[str, Any]]:
        if submission_id.startswith(INTERNAL_KEY_PREFIXES):
            return None
        try:
            resp = self._get_table().get_item(Key={"submission_id": submission_id})
        except Exception as exc:
            if _is_access_denied(exc):
                return self._get_status_from_rds_and_s3(submission_id)
            raise
        item = resp.get("Item")
        if not item:
            return None
        if item.get("status") == "PENDING":
            if self._logs_bucket and not item.get("is_verification"):
                return self._reconcile_s3_result(item)
            out = self._format_item(item)
            q = self.get_queue_metrics()
            out["queue_depth"] = q["total_backlog"]
            out["suggested_poll_ms"] = q["suggested_poll_ms"]
            return out
        return self._sync_finalized_ddb_item_to_rds(item)


class LocalSubmissionStore:
    """In-memory store simulating async Lambda judging, DLQ quarantine/redrive, and deferred RDS sync in LOCAL_MODE=1."""

    def __init__(
        self,
        db: Database,
        testcases_dir: Path,
        timeout_sec: float = 3.0,
    ) -> None:
        self._db = db
        self._testcases_dir = testcases_dir
        self._timeout_sec = timeout_sec
        self._lock = threading.Lock()
        self._items: Dict[str, Dict[str, Any]] = {}
        self._dlq: List[Dict[str, Any]] = []
        self._sec_violations: Dict[int, List[float]] = {}
        self._cooldown_until: Dict[int, float] = {}

    def check_user_cooldown(self, user_id: int) -> Optional[int]:
        with self._lock:
            until = self._cooldown_until.get(int(user_id), 0.0)
        remaining = int(until - time.time())
        return remaining if remaining > 0 else None

    def _record_local_security_violation(self, user_id: int) -> None:
        now = time.time()
        uid = int(user_id)
        win_sec = float(os.environ.get("SOAR_WINDOW_SEC", "120"))
        ban_sec = float(os.environ.get("SOAR_BAN_SEC", "60"))
        with self._lock:
            hits = [t for t in self._sec_violations.get(uid, []) if now - t < win_sec]
            hits.append(now)
            self._sec_violations[uid] = hits
            if len(hits) >= 3:
                self._cooldown_until[uid] = now + ban_sec

    def clear_user_limits(self, user_id: int) -> Dict[str, Any]:
        uid = int(user_id)
        with self._lock:
            had_cd = uid in self._cooldown_until
            self._cooldown_until.pop(uid, None)
            self._sec_violations.pop(uid, None)
        return {"user_id": uid, "cleared_keys": 1 if had_cd else 0}

    def get_queue_metrics(self) -> Dict[str, Any]:
        with self._lock:
            py_pending = sum(
                1 for x in self._items.values()
                if x.get("status") == "PENDING" and x.get("language") == "python" and not x.get("is_verification")
            )
            js_pending = sum(
                1 for x in self._items.values()
                if x.get("status") == "PENDING" and x.get("language") == "javascript" and not x.get("is_verification")
            )
            dlq_len = len(self._dlq)
        backlog = py_pending + js_pending
        return {
            "python": {"visible": py_pending, "inflight": 0},
            "javascript": {"visible": js_pending, "inflight": 0},
            "dlq": {"visible": dlq_len},
            "total_backlog": backlog,
            "suggested_poll_ms": _suggested_poll_ms(backlog),
        }

    def save_testcases(self, problem_id: str, testcases: List[Dict[str, str]]) -> None:
        problem_dir = self._testcases_dir / problem_id
        problem_dir.mkdir(parents=True, exist_ok=True)
        for idx, tc in enumerate(testcases, start=1):
            (problem_dir / f"{idx}.in").write_text(tc["input"], encoding="utf-8")
            (problem_dir / f"{idx}.out").write_text(tc["output"], encoding="utf-8")

    def run_verification_local(
        self,
        verification_id: str,
        user_id: int,
        problem_id: str,
        reference_code: str,
        language: str = "python",
    ) -> Dict[str, Any]:
        """Run an author's Verification Run without polluting contestant Submissions, then transition problem status."""
        from judge.sandbox import evaluate_submission, load_local_testcases

        lang = language if language in SUPPORTED_LANGUAGES else "python"
        testcases = load_local_testcases(self._testcases_dir, problem_id)
        if not testcases:
            verdict = {
                "status": "RUNTIME_ERROR",
                "message": f"문제 {problem_id}의 테스트케이스가 없습니다.",
                "passed": 0,
                "total": 0,
                "max_time_ms": 0,
                "results": [],
            }
        elif lang == "javascript":
            verdict = self._evaluate_javascript(reference_code, testcases)
        else:
            verdict = evaluate_submission(reference_code, testcases, timeout_sec=self._timeout_sec)

        prob_status = "PUBLISHED" if verdict["status"] == "ACCEPTED" else "QUARANTINED"
        self._db.update_problem_status(problem_id, prob_status)
        rec = {
            "submission_id": verification_id,
            "is_verification": True,
            "user_id": int(user_id),
            "problem_id": problem_id,
            "problem_status": prob_status,
            "language": lang,
            "status": verdict["status"],
            "passed_count": verdict["passed"],
            "total_count": verdict["total"],
            "max_time_ms": verdict["max_time_ms"],
            "message": verdict["message"],
            "results": verdict["results"],
            "judged_at": datetime.now(timezone.utc).isoformat(),
            "rds_synced": True,
        }
        with self._lock:
            self._items[verification_id] = rec
        return dict(rec)

    def sync_problem_verifications(self, problem_id: Optional[str] = None) -> List[Dict[str, Any]]:
        return []

    def put_pending(
        self,
        submission_id: str,
        user_id: int,
        nickname: str,
        problem_id: str,
        code: str,
        language: str = "python",
        force_failure: bool = False,
    ) -> None:
        lang = language if language in SUPPORTED_LANGUAGES else "python"
        with self._lock:
            self._items[submission_id] = {
                "submission_id": submission_id,
                "user_id": int(user_id),
                "nickname": nickname,
                "problem_id": problem_id,
                "language": lang,
                "code": code,
                "status": "PENDING",
                "passed_count": 0,
                "total_count": 0,
                "max_time_ms": 0,
                "message": "채점 대기 중...",
                "results": [],
                "judged_at": None,
                "rds_synced": False,
            }
        if force_failure:
            self._quarantine_to_local_dlq(submission_id, user_id, nickname, problem_id, code, lang)
            return
        if os.environ.get("LOCAL_SYNC_JUDGE") == "1":
            self._run_async_judge(submission_id, user_id, problem_id, code, lang)
            return
        thread = threading.Thread(
            target=self._run_async_judge,
            args=(submission_id, user_id, problem_id, code, lang),
            daemon=True,
        )
        thread.start()

    def _quarantine_to_local_dlq(
        self,
        submission_id: str,
        user_id: int,
        nickname: str,
        problem_id: str,
        code: str,
        language: str,
    ) -> None:
        judged_at = datetime.now(timezone.utc).isoformat()
        msg = "채점 워커 반복 오류(maxReceiveCount=2)로 DLQ에 격리되어 SYSTEM_ERROR로 자동 종결되었습니다."
        rds_synced = self._try_insert_rds(
            submission_id=submission_id,
            user_id=user_id,
            problem_id=problem_id,
            status="SYSTEM_ERROR",
            passed_count=0,
            total_count=0,
            max_time_ms=0,
            message=msg,
            code=code,
            language=language,
        )
        with self._lock:
            self._dlq.append(
                {
                    "submission_id": submission_id,
                    "user_id": int(user_id),
                    "nickname": nickname,
                    "problem_id": problem_id,
                    "code": code,
                    "language": language,
                }
            )
            self._items[submission_id] = {
                "submission_id": submission_id,
                "user_id": int(user_id),
                "nickname": nickname,
                "problem_id": problem_id,
                "language": language,
                "code": code,
                "status": "SYSTEM_ERROR",
                "passed_count": 0,
                "total_count": 0,
                "max_time_ms": 0,
                "message": msg,
                "results": [],
                "judged_at": judged_at,
                "dlq_quarantined": True,
                "rds_synced": rds_synced,
            }

    def redrive_dlq(self, max_messages: int = 10) -> Dict[str, Any]:
        with self._lock:
            batch = self._dlq[: max(1, int(max_messages))]
            self._dlq = self._dlq[len(batch) :]
        redriven_ids: List[str] = []
        for job in batch:
            sid = job["submission_id"]
            redriven_ids.append(sid)
            self.put_pending(
                submission_id=sid,
                user_id=int(job["user_id"]),
                nickname=str(job.get("nickname") or "aws_student"),
                problem_id=str(job["problem_id"]),
                code=str(job["code"]),
                language=str(job.get("language") or "python"),
                force_failure=False,
            )
        return {"redriven": len(redriven_ids), "submission_ids": redriven_ids}

    def _try_insert_rds(self, **kwargs: Any) -> bool:
        try:
            self._db.insert_submission(**kwargs)
            return True
        except DatabaseUnavailableError:
            return False

    def sync_unsynced_to_rds(self) -> int:
        with self._lock:
            unsynced = [
                dict(v)
                for v in self._items.values()
                if v.get("status") != "PENDING" and not v.get("rds_synced") and not v.get("is_verification")
            ]
        count = 0
        for item in unsynced:
            if self._try_insert_rds(
                submission_id=item["submission_id"],
                user_id=int(item["user_id"]),
                problem_id=item["problem_id"],
                status=item["status"],
                passed_count=int(item["passed_count"]),
                total_count=int(item["total_count"]),
                max_time_ms=int(item["max_time_ms"]),
                message=item.get("message", ""),
                code=item.get("code", ""),
                language=item.get("language", "python"),
            ):
                with self._lock:
                    if item["submission_id"] in self._items:
                        self._items[item["submission_id"]]["rds_synced"] = True
                count += 1
        return count

    def _evaluate_javascript(self, code: str, testcases: List[Dict[str, str]]) -> Dict[str, Any]:
        payload = json.dumps({"code": code, "testcases": testcases, "timeout_sec": self._timeout_sec})
        try:
            proc = subprocess.run(
                ["node", str(JS_SANDBOX_SCRIPT)],
                input=payload,
                text=True,
                capture_output=True,
                timeout=max(10.0, self._timeout_sec * (len(testcases) + 2)),
            )
            if proc.returncode != 0:
                raise RuntimeError(proc.stderr.strip() or f"node exited {proc.returncode}")
            return json.loads(proc.stdout)
        except Exception as exc:
            return {
                "status": "SYSTEM_ERROR",
                "message": f"JavaScript 로컬 채점 실패: {exc}",
                "passed": 0,
                "total": len(testcases),
                "max_time_ms": 0,
                "results": [],
            }

    def _run_async_judge(
        self,
        submission_id: str,
        user_id: int,
        problem_id: str,
        code: str,
        language: str = "python",
    ) -> None:
        from judge.sandbox import evaluate_submission, load_local_testcases

        default_tc_dir = Path(__file__).resolve().parent.parent / "testcases"
        testcases = load_local_testcases(self._testcases_dir, problem_id) or load_local_testcases(default_tc_dir, problem_id)
        if not testcases:
            verdict = {
                "status": "RUNTIME_ERROR",
                "message": f"문제 {problem_id}의 테스트케이스를 찾을 수 없습니다.",
                "passed": 0,
                "total": 0,
                "max_time_ms": 0,
                "results": [],
            }
        elif language == "javascript":
            verdict = self._evaluate_javascript(code, testcases)
        else:
            verdict = evaluate_submission(code, testcases, timeout_sec=self._timeout_sec)

        judged_at = datetime.now(timezone.utc).isoformat()
        rds_synced = self._try_insert_rds(
            submission_id=submission_id,
            user_id=user_id,
            problem_id=problem_id,
            status=verdict["status"],
            passed_count=verdict["passed"],
            total_count=verdict["total"],
            max_time_ms=verdict["max_time_ms"],
            message=verdict["message"],
            code=code,
            language=language,
        )
        with self._lock:
            self._items[submission_id] = {
                "submission_id": submission_id,
                "user_id": int(user_id),
                "problem_id": problem_id,
                "language": language,
                "code": code,
                "status": verdict["status"],
                "passed_count": verdict["passed"],
                "total_count": verdict["total"],
                "max_time_ms": verdict["max_time_ms"],
                "message": verdict["message"],
                "results": verdict["results"],
                "judged_at": judged_at,
                "rds_synced": rds_synced,
            }
        if verdict["status"] == "SECURITY_BLOCKED":
            self._record_local_security_violation(user_id)

    def get_status(self, submission_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            item = self._items.get(submission_id)
            snap = dict(item) if item else None
        if not snap:
            return None
        if snap.get("status") != "PENDING" and not snap.get("rds_synced") and not snap.get("is_verification"):
            self.sync_unsynced_to_rds()
            with self._lock:
                snap = dict(self._items[submission_id])
        snap.pop("code", None)
        if snap.get("status") == "PENDING":
            q = self.get_queue_metrics()
            snap["queue_depth"] = q["total_backlog"]
            snap["suggested_poll_ms"] = q["suggested_poll_ms"]
        return snap

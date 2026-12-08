"""EventBridge-triggered SOAR & Resilience Sweeper Lambda:
1) Auto-bans repeat SECURITY_BLOCKED offenders (Cooldown).
2) Periodically sweeps DLQ & zombie PENDING Submissions into SYSTEM_ERROR so no contestant hangs forever.
"""

import json
import os
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

SOAR_THRESHOLD = int(os.environ.get("SOAR_VIOLATION_THRESHOLD", "3"))
SOAR_WINDOW_SEC = int(os.environ.get("SOAR_WINDOW_SEC", "120"))
SOAR_BAN_SEC = int(os.environ.get("SOAR_BAN_SEC", "60"))
ZOMBIE_TIMEOUT_SEC = int(os.environ.get("ZOMBIE_TIMEOUT_SEC", "60"))
INTERNAL_PREFIXES = ("ratelimit#", "cooldown#", "secviol#", "probver#", "verif#")


def _mark_submission_system_error(table: Any, submission_id: str, reason: str, dlq_quarantined: bool = False) -> bool:
    if not submission_id or submission_id.startswith(INTERNAL_PREFIXES):
        return False
    judged_at = datetime.now(timezone.utc).isoformat()
    try:
        table.update_item(
            Key={"submission_id": submission_id},
            UpdateExpression=(
                "SET #st = :st, passed_count = :zero, total_count = :zero, max_time_ms = :zero, "
                "verdict_detail = :vd, message = :msg, judged_at = :ja, rds_synced = :rs, "
                "dlq_quarantined = :dq"
            ),
            ConditionExpression="#st = :pending",
            ExpressionAttributeNames={"#st": "status"},
            ExpressionAttributeValues={
                ":pending": "PENDING",
                ":st": "SYSTEM_ERROR",
                ":zero": 0,
                ":vd": "[]",
                ":msg": reason,
                ":ja": judged_at,
                ":rs": False,
                ":dq": bool(dlq_quarantined),
            },
        )
        return True
    except Exception as exc:
        code = getattr(exc, "response", {}).get("Error", {}).get("Code", "")
        if code == "ConditionalCheckFailedException":
            return False
        print(f"[WARN] Sweeper update failed for {submission_id}: {exc!r}", flush=True)
        return False


def _sweep_dlq_and_zombies(
    table: Any,
    sqs_client: Optional[Any],
    sns_client: Optional[Any],
    dlq_url: str,
    topic_arn: str,
) -> Dict[str, Any]:
    dlq_recovered: List[str] = []
    zombie_recovered: List[str] = []

    # 1) Inspect DLQ messages (without deleting so Admin Redrive can still inspect/replay them).
    if dlq_url and sqs_client is not None:
        try:
            resp = sqs_client.receive_message(
                QueueUrl=dlq_url,
                MaxNumberOfMessages=10,
                VisibilityTimeout=5,
                WaitTimeSeconds=0,
            )
            for msg in resp.get("Messages", []):
                try:
                    body = json.loads(msg.get("body") or msg.get("Body") or "{}")
                except Exception:
                    body = {}
                sid = str(body.get("submission_id") or "")
                if sid and _mark_submission_system_error(
                    table,
                    sid,
                    "채점 워커 반복 오류로 DLQ에 격리되어 자동 종료되었습니다.",
                    dlq_quarantined=True,
                ):
                    dlq_recovered.append(sid)
        except Exception as exc:
            print(f"[WARN] DLQ sweep skipped: {exc!r}", flush=True)

    # 2) Sweep stale PENDING submissions older than ZOMBIE_TIMEOUT_SEC (protects against Lambda 30s hard timeout / OOM).
    now = int(time.time())
    scan_fn = getattr(table, "scan", None)
    if callable(scan_fn):
        try:
            items = scan_fn().get("Items", [])
            for item in items:
                sid = str(item.get("submission_id") or "")
                if not sid or sid.startswith(INTERNAL_PREFIXES) or item.get("status") != "PENDING":
                    continue
                exp = int(item.get("expires_at") or 0)
                created_epoch = (exp - 86400) if exp > 86400 else 0
                if created_epoch > 0 and (now - created_epoch) >= ZOMBIE_TIMEOUT_SEC:
                    if _mark_submission_system_error(
                        table,
                        sid,
                        "채점 응답 시간 초과(좀비 PENDING 감지)로 자동 종료되었습니다.",
                        dlq_quarantined=False,
                    ):
                        zombie_recovered.append(sid)
        except Exception as exc:
            print(f"[WARN] Zombie PENDING scan skipped: {exc!r}", flush=True)

    total_fixed = len(dlq_recovered) + len(zombie_recovered)
    alert_sent = False
    if topic_arn and sns_client is not None and total_fixed > 0:
        sns_client.publish(
            TopicArn=topic_arn,
            Subject=f"[OnlineJudge Sweeper] 미결 채점 {total_fixed}건 자동 복구 완료",
            Message=(
                f"DLQ 격리 종결: {len(dlq_recovered)}건 ({', '.join(dlq_recovered) or '-'})\n"
                f"좀비 PENDING 종결: {len(zombie_recovered)}건 ({', '.join(zombie_recovered) or '-'})"
            ),
        )
        alert_sent = True

    print(
        json.dumps(
            {
                "event": "SWEEPER_COMPLETED",
                "dlq_recovered": dlq_recovered,
                "zombie_recovered": zombie_recovered,
                "alert_sent": alert_sent,
            }
        ),
        flush=True,
    )
    return {
        "action": "sweep",
        "dlq_recovered": dlq_recovered,
        "zombie_recovered": zombie_recovered,
        "total_recovered": total_fixed,
        "sent": alert_sent,
    }


def lambda_handler(
    event: Dict[str, Any],
    _context: Any = None,
    ddb_table: Optional[Any] = None,
    sns_client: Optional[Any] = None,
    sqs_client: Optional[Any] = None,
) -> Dict[str, Any]:
    topic_arn = os.environ.get("SNS_TOPIC_ARN", "")
    table_name = os.environ.get("DDB_TABLE", "")
    dlq_url = str(event.get("dlq_url") or os.environ.get("DLQ_URL", ""))
    action = event.get("action")

    if action in ("sweep", "daily_digest"):
        table = ddb_table or _boto_table(table_name)
        sqs = sqs_client or (_boto_client("sqs") if dlq_url else None)
        sns = sns_client or (_boto_client("sns") if topic_arn else None)
        res = _sweep_dlq_and_zombies(table, sqs, sns, dlq_url, topic_arn)
        if action == "daily_digest" and topic_arn and sns is not None and not res["sent"]:
            sns.publish(
                TopicArn=topic_arn,
                Subject="[OnlineJudge] 운영 복구 점검 리포트",
                Message=f"주기적 Sweeper 점검 완료 (복구 건수: {res['total_recovered']}건).",
            )
            res["sent"] = True
        return res

    detail = event.get("detail") or {}
    user_id = int(detail.get("user_id", 0))
    if user_id <= 0:
        return {"ignored": True}

    nickname = str(detail.get("nickname") or "unknown")
    problem_id = str(detail.get("problem_id") or "")
    language = str(detail.get("language") or "python")

    now = int(time.time())
    bucket = now // SOAR_WINDOW_SEC
    table = ddb_table or _boto_table(table_name)
    resp = table.update_item(
        Key={"submission_id": f"secviol#{user_id}#{bucket}"},
        UpdateExpression="ADD #hits :one SET #exp = :exp",
        ExpressionAttributeNames={"#hits": "hits", "#exp": "expires_at"},
        ExpressionAttributeValues={":one": 1, ":exp": (bucket + 2) * SOAR_WINDOW_SEC},
        ReturnValues="UPDATED_NEW",
    )
    hits = int(resp.get("Attributes", {}).get("hits", 1))
    banned = False

    if hits >= SOAR_THRESHOLD:
        table.put_item(
            Item={
                "submission_id": f"cooldown#{user_id}",
                "user_id": user_id,
                "reason": f"SECURITY_BLOCKED {hits}회 누적 ({SOAR_BAN_SEC}초 자동 차단)",
                "expires_at": now + SOAR_BAN_SEC,
            }
        )
        banned = True
        if topic_arn:
            sns = sns_client or _boto_client("sns")
            sns.publish(
                TopicArn=topic_arn,
                Subject=f"[OnlineJudge SOAR] 사용자 자동 임시 차단 ({nickname})",
                Message=(
                    f"사용자 {nickname} (user_id={user_id})가 {SOAR_WINDOW_SEC}초 내 {hits}회 보안 정책 위반({language}/{problem_id})을 "
                    f"발생시켜 {SOAR_BAN_SEC}초간 제출이 자동 차단되었습니다."
                ),
            )

    print(
        json.dumps({"event": "SOAR_EVALUATED", "user_id": user_id, "hits": hits, "banned": banned}),
        flush=True,
    )
    return {"user_id": user_id, "hits": hits, "banned": banned}


def _boto_client(service: str) -> Any:
    import boto3  # type: ignore

    return boto3.client(service)


def _boto_table(table_name: str) -> Any:
    import boto3  # type: ignore

    return boto3.resource("dynamodb").Table(table_name)

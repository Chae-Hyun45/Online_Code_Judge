from __future__ import annotations

import io
import json
from typing import Any, Dict, List

from backend.db import Database
from backend.store import DynamoSubmissionStore
from judge.handler import lambda_handler


class FakeClientError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.response = {"Error": {"Code": code, "Message": code}}


class FakeS3Client:
    def __init__(self) -> None:
        self.objects: Dict[tuple[str, str], bytes] = {}

    def put_object(self, Bucket: str, Key: str, Body: bytes, **_kwargs: Any) -> Dict[str, Any]:
        data = Body.encode("utf-8") if isinstance(Body, str) else bytes(Body)
        self.objects[(Bucket, Key)] = data
        return {}

    def get_object(self, Bucket: str, Key: str) -> Dict[str, Any]:
        if (Bucket, Key) not in self.objects:
            raise FakeClientError("NoSuchKey")
        return {"Body": io.BytesIO(self.objects[(Bucket, Key)])}

    def list_objects_v2(self, Bucket: str, Prefix: str = "") -> Dict[str, Any]:
        contents = [
            {"Key": k}
            for (b, k) in sorted(self.objects)
            if b == Bucket and k.startswith(Prefix)
        ]
        return {"Contents": contents}


class FakeDynamoTable:
    def __init__(self) -> None:
        self.items: Dict[str, Dict[str, Any]] = {}

    def put_item(self, Item: Dict[str, Any]) -> Dict[str, Any]:
        self.items[Item["submission_id"]] = dict(Item)
        return {}

    def get_item(self, Key: Dict[str, Any]) -> Dict[str, Any]:
        item = self.items.get(Key["submission_id"])
        return {"Item": dict(item)} if item else {}

    def update_item(
        self,
        Key: Dict[str, Any],
        UpdateExpression: str,
        ExpressionAttributeNames: Dict[str, str],
        ExpressionAttributeValues: Dict[str, Any],
        ConditionExpression: str = "",
    ) -> Dict[str, Any]:
        item = self.items.setdefault(Key["submission_id"], {"submission_id": Key["submission_id"]})
        if ConditionExpression == "#st = :pending":
            if item.get("status") != ExpressionAttributeValues[":pending"]:
                raise FakeClientError("ConditionalCheckFailedException")
        if ConditionExpression == "attribute_not_exists(rds_synced) OR rds_synced = :false":
            if item.get("rds_synced") is True:
                raise FakeClientError("ConditionalCheckFailedException")
            item["rds_synced"] = ExpressionAttributeValues[":true"]
            return {}
        if ":st" in ExpressionAttributeValues:
            item["status"] = ExpressionAttributeValues[":st"]
        if ":pc" in ExpressionAttributeValues:
            item["passed_count"] = ExpressionAttributeValues[":pc"]
        if ":tc" in ExpressionAttributeValues:
            item["total_count"] = ExpressionAttributeValues[":tc"]
        if ":mt" in ExpressionAttributeValues:
            item["max_time_ms"] = ExpressionAttributeValues[":mt"]
        if ":vd" in ExpressionAttributeValues:
            item["verdict_detail"] = ExpressionAttributeValues[":vd"]
        if ":msg" in ExpressionAttributeValues:
            item["message"] = ExpressionAttributeValues[":msg"]
        if ":ja" in ExpressionAttributeValues:
            item["judged_at"] = ExpressionAttributeValues[":ja"]
        if ":rs" in ExpressionAttributeValues:
            item["rds_synced"] = ExpressionAttributeValues[":rs"]
        if ":dq" in ExpressionAttributeValues:
            item["dlq_quarantined"] = ExpressionAttributeValues[":dq"]
        return {}

    def scan(self) -> Dict[str, Any]:
        return {"Items": [dict(v) for v in self.items.values()]}


class FakeCloudWatchClient:
    def __init__(self) -> None:
        self.calls: List[Dict[str, Any]] = []

    def put_metric_data(self, Namespace: str, MetricData: List[Dict[str, Any]]) -> Dict[str, Any]:
        self.calls.append({"Namespace": Namespace, "MetricData": MetricData})
        return {}


class FakeSnsClient:
    def __init__(self) -> None:
        self.published: List[Dict[str, Any]] = []

    def publish(self, TopicArn: str, Subject: str, Message: str) -> Dict[str, Any]:
        self.published.append({"TopicArn": TopicArn, "Subject": Subject, "Message": Message})
        return {"MessageId": "msg-1"}


def _setup_store(enable_direct_sns: bool = False):
    db = Database(local_mode=True, sqlite_path=":memory:")
    db.init_db()
    s3 = FakeS3Client()
    ddb = FakeDynamoTable()
    cw = FakeCloudWatchClient()
    sns = FakeSnsClient()

    # Seed valid testcases plus macOS AppleDouble junk files that must be ignored.
    s3.put_object(Bucket="assets-bkt", Key="testcases/P1/01.in", Body=b"1 2\n")
    s3.put_object(Bucket="assets-bkt", Key="testcases/P1/01.out", Body=b"3\n")
    s3.put_object(Bucket="assets-bkt", Key="testcases/P1/02.in", Body=b"10 20\n")
    s3.put_object(Bucket="assets-bkt", Key="testcases/P1/02.out", Body=b"30\n")
    s3.put_object(Bucket="assets-bkt", Key="testcases/P1/._01.in", Body=b"junk")
    s3.put_object(Bucket="assets-bkt", Key="testcases/P1/._01.out", Body=b"junk")

    store = DynamoSubmissionStore(
        table_name="online-judge-submissions",
        db=db,
        assets_bucket="assets-bkt",
        logs_bucket="logs-bkt",
        sns_topic_arn="arn:aws:sns:us-east-1:123456789012:alerts",
        enable_direct_sns=enable_direct_sns,
        ddb_table=ddb,
        s3_client=s3,
        cw_client=cw,
        sns_client=sns,
    )
    return db, s3, ddb, cw, sns, store


def _s3_event(bucket: str, key: str) -> Dict[str, Any]:
    return {"Records": [{"s3": {"bucket": {"name": bucket}, "object": {"key": key}}}]}


def test_s3_pipeline_accepted_and_idempotent_poll():
    db, s3, _ddb, cw, sns, store = _setup_store()

    store.put_pending(
        submission_id="sub-ac-1",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="a, b = map(int, input().split())\nprint(a + b)\n",
    )

    job = json.loads(s3.objects[("logs-bkt", "jobs/python/sub-ac-1.json")].decode("utf-8"))
    assert job["testcase_keys"] == [
        ["testcases/P1/01.in", "testcases/P1/01.out"],
        ["testcases/P1/02.in", "testcases/P1/02.out"],
    ]

    # Before Lambda runs, status stays PENDING.
    assert store.get_status("sub-ac-1")["status"] == "PENDING"

    # S3 trigger invokes Lambda handler.
    resp = lambda_handler(_s3_event("logs-bkt", "jobs/python/sub-ac-1.json"), s3_client=s3)
    assert resp == {"processed": 1}

    # Glacier archive file was written under submissions/YYYY/MM/DD/.
    archive_keys = [
        k for (b, k) in s3.objects if b == "logs-bkt" and k.startswith("submissions/") and k.endswith("sub-ac-1.json")
    ]
    assert len(archive_keys) == 1

    # First poll reconciles S3 result into DDB, RDS, and complementary CloudWatch metrics.
    status1 = store.get_status("sub-ac-1")
    assert status1["status"] == "ACCEPTED"
    assert status1["passed_count"] == 2
    assert status1["total_count"] == 2
    assert len(db.list_recent_submissions()) == 1
    assert len(cw.calls) == 1
    # Must not double-count metrics already emitted by Lambda CloudWatch Logs MetricFilters.
    emitted_names = {m["MetricName"] for m in cw.calls[0]["MetricData"]}
    assert emitted_names == {"JudgeDurationMs"}
    assert sns.published == []

    # Second poll reads finalized DDB item without duplicating CW/RDS side effects.
    status2 = store.get_status("sub-ac-1")
    assert status2["status"] == "ACCEPTED"
    assert len(cw.calls) == 1


def test_s3_pipeline_security_blocked_no_duplicate_sns_by_default():
    db, s3, _ddb, cw, sns, store = _setup_store(enable_direct_sns=False)

    store.put_pending(
        submission_id="sub-sec-default",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="import os\nos.system('id')\n",
    )

    lambda_handler(_s3_event("logs-bkt", "jobs/python/sub-sec-default.json"), s3_client=s3)

    status1 = store.get_status("sub-sec-default")
    assert status1["status"] == "SECURITY_BLOCKED"
    assert sns.published == []  # Delegated solely to CW MetricFilter -> Alarm -> SNS.
    assert {m["MetricName"] for m in cw.calls[0]["MetricData"]} == {"JudgeDurationMs"}
    assert len(db.list_recent_submissions()) == 1


def test_s3_pipeline_security_blocked_triggers_sns_once_when_enabled():
    db, s3, _ddb, cw, sns, store = _setup_store(enable_direct_sns=True)

    store.put_pending(
        submission_id="sub-sec-1",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="import os\nos.system('id')\n",
    )

    lambda_handler(_s3_event("logs-bkt", "jobs/python/sub-sec-1.json"), s3_client=s3)

    status1 = store.get_status("sub-sec-1")
    status2 = store.get_status("sub-sec-1")
    assert status1["status"] == "SECURITY_BLOCKED"
    assert status2["status"] == "SECURITY_BLOCKED"
    assert len(sns.published) == 1
    assert "SECURITY_BLOCKED" in sns.published[0]["Subject"]
    assert len(cw.calls) == 1
    assert len(db.list_recent_submissions()) == 1


def test_s3_pipeline_concurrent_reconcile_conditional_check():
    db, s3, ddb, cw, sns, store = _setup_store()

    store.put_pending(
        submission_id="sub-race-1",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="a, b = map(int, input().split())\nprint(a + b)\n",
    )
    lambda_handler(_s3_event("logs-bkt", "jobs/python/sub-race-1.json"), s3_client=s3)

    # Simulate another worker finalizing DDB after this worker read PENDING.
    orig_get_item = ddb.get_item
    calls = {"n": 0}

    def racing_get_item(Key: Dict[str, Any]) -> Dict[str, Any]:
        calls["n"] += 1
        if calls["n"] == 1:
            stale = orig_get_item(Key)
            ddb.items[Key["submission_id"]]["status"] = "ACCEPTED"
            ddb.items[Key["submission_id"]]["passed_count"] = 2
            ddb.items[Key["submission_id"]]["total_count"] = 2
            return stale
        return orig_get_item(Key)

    ddb.get_item = racing_get_item  # type: ignore[method-assign]
    res = store.get_status("sub-race-1")
    assert res["status"] == "ACCEPTED"
    assert res["passed_count"] == 2
    assert cw.calls == []
    assert sns.published == []
    assert db.list_recent_submissions() == []


def test_s3_pipeline_mys3role_fallback_without_dynamodb(capsys):
    db, s3, ddb, cw, sns, store = _setup_store()

    def deny(*_args: Any, **_kwargs: Any) -> Any:
        raise FakeClientError("AccessDeniedException")

    ddb.put_item = deny  # type: ignore[method-assign]
    ddb.get_item = deny  # type: ignore[method-assign]

    store.put_pending(
        submission_id="sub-s3-only-1",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="a, b = map(int, input().split())\nprint(a + b)\n",
    )

    pending = store.get_status("sub-s3-only-1")
    assert pending is not None
    assert pending["status"] == "PENDING"
    assert db.get_submission("sub-s3-only-1")["status"] == "PENDING"

    lambda_handler(_s3_event("logs-bkt", "jobs/python/sub-s3-only-1.json"), s3_client=s3)
    out = capsys.readouterr().out
    log_events = [json.loads(line) for line in out.strip().splitlines() if "JUDGE_VERDICT" in line]
    assert len(log_events) == 1
    assert log_events[0]["submission_id"] == "sub-s3-only-1"
    assert log_events[0]["status"] == "ACCEPTED"

    final = store.get_status("sub-s3-only-1")
    assert final is not None
    assert final["status"] == "ACCEPTED"
    assert final["passed_count"] == 2
    assert final["total_count"] == 2
    assert db.get_submission("sub-s3-only-1")["status"] == "ACCEPTED"
    assert cw.calls == []
    assert sns.published == []


def test_s3_pipeline_transient_retry_and_background_reconcile():
    import time as _time

    db = Database(local_mode=True, sqlite_path=":memory:")
    db.init_db()
    s3 = FakeS3Client()
    ddb = FakeDynamoTable()
    cw = FakeCloudWatchClient()
    sns = FakeSnsClient()

    s3.put_object(Bucket="assets-bkt", Key="testcases/P1/01.in", Body=b"2 3\n")
    s3.put_object(Bucket="assets-bkt", Key="testcases/P1/01.out", Body=b"5\n")

    # Simulate one transient S3 put_object failure before succeeding.
    orig_put = s3.put_object
    flaky = {"n": 0}

    def flaky_put_object(*args: Any, **kwargs: Any) -> Dict[str, Any]:
        if kwargs.get("Key", "").startswith("jobs/") and flaky["n"] == 0:
            flaky["n"] += 1
            raise FakeClientError("SlowDown")
        return orig_put(*args, **kwargs)

    s3.put_object = flaky_put_object  # type: ignore[method-assign]

    store = DynamoSubmissionStore(
        table_name="online-judge-submissions",
        db=db,
        assets_bucket="assets-bkt",
        logs_bucket="logs-bkt",
        enable_bg_reconcile=True,
        bg_poll_interval_sec=0.05,
        bg_max_wait_sec=2.0,
        ddb_table=ddb,
        s3_client=s3,
        cw_client=cw,
        sns_client=sns,
    )
    store.put_pending(
        submission_id="sub-bg-1",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="a, b = map(int, input().split())\nprint(a + b)\n",
    )
    assert flaky["n"] == 1  # Retried once and succeeded.

    # Lambda finishes, and client NEVER polls /api/status.
    lambda_handler(_s3_event("logs-bkt", "jobs/python/sub-bg-1.json"), s3_client=s3)

    deadline = _time.monotonic() + 1.5
    while _time.monotonic() < deadline:
        row = db.get_submission("sub-bg-1")
        if row and row["status"] == "ACCEPTED":
            break
        _time.sleep(0.05)

    row = db.get_submission("sub-bg-1")
    assert row is not None and row["status"] == "ACCEPTED"
    assert ddb.items["sub-bg-1"]["status"] == "ACCEPTED"


class FakeCounterTable:
    """Mimics DynamoDB ADD + conditional 'hits < limit' for the shared rate limiter."""

    def __init__(self, error_code: str = "") -> None:
        self.items: Dict[str, Dict[str, Any]] = {}
        self.error_code = error_code

    def update_item(self, Key: Dict[str, Any], ExpressionAttributeValues: Dict[str, Any], **_kw: Any) -> Dict[str, Any]:
        if self.error_code:
            raise FakeClientError(self.error_code)
        item = self.items.setdefault(Key["submission_id"], {})
        if item.get("hits", 0) >= ExpressionAttributeValues[":limit"]:
            raise FakeClientError("ConditionalCheckFailedException")
        item["hits"] = item.get("hits", 0) + 1
        item["expires_at"] = ExpressionAttributeValues[":exp"]
        return {}

    def delete_item(self, Key: Dict[str, Any]) -> Dict[str, Any]:
        self.items.pop(Key["submission_id"], None)
        return {}


def test_shared_rate_limit_spans_multiple_instances():
    table = FakeCounterTable()
    # Two ASG instances sharing one DynamoDB table must enforce one combined limit.
    ec2_a = DynamoSubmissionStore(table_name="t", ddb_table=table)
    ec2_b = DynamoSubmissionStore(table_name="t", ddb_table=table)
    results = [store.consume_rate_token(7, 3) for store in (ec2_a, ec2_b, ec2_a, ec2_b)]
    assert results == [True, True, True, False]
    assert ec2_a.consume_rate_token(8, 3) is True  # other users unaffected
    assert ec2_a.get_status(next(iter(table.items))) is None  # counters never leak via /api/status
    ec2_a.clear_user_limits(7)
    assert ec2_b.consume_rate_token(7, 3) is True

    denied = DynamoSubmissionStore(table_name="t", ddb_table=FakeCounterTable("AccessDeniedException"))
    assert denied.consume_rate_token(7, 3) is None  # caller falls back to per-instance limit


def test_lambda_failure_writes_system_error_and_reraises():
    s3 = FakeS3Client()
    s3.put_object(Bucket="logs-bkt", Key="jobs/sub-broken.json", Body=b"{not json")
    try:
        lambda_handler(_s3_event("logs-bkt", "jobs/sub-broken.json"), s3_client=s3)
        raise AssertionError("handler must re-raise so the Lambda Errors alarm fires")
    except json.JSONDecodeError:
        pass
    result = json.loads(s3.objects[("logs-bkt", "results/sub-broken.json")])
    assert result["verdict"]["status"] == "SYSTEM_ERROR"


def test_s3_prefix_routing_and_nodejs_lambda_handler():
    import subprocess
    from pathlib import Path

    db, s3, _ddb, _cw, _sns, store = _setup_store()
    store.put_pending(
        submission_id="sub-js-1",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="const [a,b]=readInput().trim().split(/\\s+/).map(Number);console.log(a+b);\n",
        language="javascript",
    )
    js_key = "jobs/javascript/sub-js-1.json"
    assert ("logs-bkt", js_key) in s3.objects
    job = json.loads(s3.objects[("logs-bkt", js_key)].decode("utf-8"))
    assert job["language"] == "javascript"

    # Run the real Node.js Lambda handler (judge_js/handler.js) against an in-memory S3 stub.
    handler_path = Path(__file__).resolve().parent.parent / "judge_js" / "handler.js"
    seed_objs = {f"{b}/{k}": v.decode("utf-8") for (b, k), v in s3.objects.items()}
    script = """
const h = require(process.argv[1]);
const store = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const s3 = {
  async getText(b, k) {
    const v = store[b + '/' + k];
    if (v === undefined) throw new Error('NoSuchKey:' + k);
    return v;
  },
  async putJson(b, k, obj) { store[b + '/' + k] = JSON.stringify(obj); },
};
(async () => {
  await h.handler({Records: [{s3: {bucket: {name: 'logs-bkt'}, object: {key: 'jobs/javascript/sub-js-1.json'}}}]}, null, s3);
  store['logs-bkt/jobs/javascript/sub-js-bad.json'] = '{broken';
  let threw = false;
  try {
    await h.handler({Records: [{s3: {bucket: {name: 'logs-bkt'}, object: {key: 'jobs/javascript/sub-js-bad.json'}}}]}, null, s3);
  } catch (_) { threw = true; }
  // Passing a callback function as 3rd arg (like AWS Lambda runtime does) must call getDefaultS3(), not treat callback as s3.
  let cbIgnored = false;
  try {
    await h.handler({Records: []}, {}, () => {});
    cbIgnored = true;
  } catch (err) {
    cbIgnored = String(err && err.message ? err.message : err).includes('@aws-sdk/client-s3');
  }
  process.stdout.write(JSON.stringify({threw, cbIgnored, result: JSON.parse(store['logs-bkt/results/sub-js-1.json']), bad: JSON.parse(store['logs-bkt/results/sub-js-bad.json'])}));
})();
"""
    proc = subprocess.run(
        ["node", "-e", script, str(handler_path)],
        input=json.dumps(seed_objs),
        text=True,
        capture_output=True,
        check=True,
    )
    # Last line of stdout has the JSON result (earlier lines are JUDGE_VERDICT structured logs).
    out = json.loads(proc.stdout.splitlines()[-1])
    assert out["result"]["verdict"]["status"] == "ACCEPTED"
    assert out["result"]["verdict"]["passed"] == 2
    assert out["threw"] is True
    assert out["cbIgnored"] is True
    assert out["bad"]["verdict"]["status"] == "SYSTEM_ERROR"

    # Reconcile Node.js Lambda S3 result back through DynamoSubmissionStore -> RDS.
    s3.put_object(Bucket="logs-bkt", Key="results/sub-js-1.json", Body=json.dumps(out["result"]).encode("utf-8"))
    polled = store.get_status("sub-js-1")
    assert polled["status"] == "ACCEPTED"
    assert polled["language"] == "javascript"
    assert db.get_submission("sub-js-1")["language"] == "javascript"


class FakeSqsClient:
    def __init__(self) -> None:
        self.sent: List[Dict[str, Any]] = []

    def send_message(self, QueueUrl: str, MessageBody: str) -> Dict[str, Any]:
        self.sent.append({"QueueUrl": QueueUrl, "MessageBody": MessageBody})
        return {"MessageId": f"sqs-{len(self.sent)}"}


def test_sqs_dispatch_and_lambda_sqs_consumption_with_dlq_behavior():
    db, s3, ddb, cw, sns, _ = _setup_store()
    sqs = FakeSqsClient()
    store = DynamoSubmissionStore(
        table_name="online-judge-submissions",
        db=db,
        assets_bucket="assets-bkt",
        logs_bucket="logs-bkt",
        sqs_python_queue_url="https://sqs.us-east-1.amazonaws.com/123/py",
        sqs_js_queue_url="https://sqs.us-east-1.amazonaws.com/123/js",
        ddb_table=ddb,
        s3_client=s3,
        sqs_client=sqs,
        cw_client=cw,
        sns_client=sns,
    )

    store.put_pending(
        submission_id="sub-sqs-py",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="a, b = map(int, input().split())\nprint(a + b)\n",
        language="python",
    )
    store.put_pending(
        submission_id="sub-sqs-js",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="console.log(3);\n",
        language="javascript",
    )
    assert [m["QueueUrl"] for m in sqs.sent] == [
        "https://sqs.us-east-1.amazonaws.com/123/py",
        "https://sqs.us-east-1.amazonaws.com/123/js",
    ]
    # Primary SQS path does not write duplicate jobs/*.json objects to S3.
    assert not any(k.startswith("jobs/") for (_, k) in s3.objects)

    # Python Lambda consumes SQS event directly.
    sqs_event = {
        "Records": [
            {
                "eventSource": "aws:sqs",
                "messageId": "m-1",
                "attributes": {"ApproximateReceiveCount": "1"},
                "body": sqs.sent[0]["MessageBody"],
            }
        ]
    }
    assert lambda_handler(sqs_event, s3_client=s3) == {"processed": 1}
    polled = store.get_status("sub-sqs-py")
    assert polled["status"] == "ACCEPTED" and polled["passed_count"] == 2

    # Broken SQS job on attempt 1 re-raises without final SYSTEM_ERROR (allows SQS retry);
    # attempt 2 writes SYSTEM_ERROR so user poll terminates before message lands in DLQ.
    broken_body = json.dumps({"submission_id": "sub-dlq-1", "logs_bucket": "logs-bkt"})
    for attempt in ("1", "2"):
        try:
            lambda_handler(
                {
                    "Records": [
                        {
                            "eventSource": "aws:sqs",
                            "messageId": "m-bad",
                            "attributes": {"ApproximateReceiveCount": attempt},
                            "body": broken_body,
                        }
                    ]
                },
                s3_client=s3,
            )
            raise AssertionError("expected KeyError on missing problem_id/code")
        except KeyError:
            pass
        has_err = ("logs-bkt", "results/sub-dlq-1.json") in s3.objects
        assert has_err is (attempt == "2")


def test_soar_lambda_and_step_functions_workflow_handlers(monkeypatch):
    from judge.soar_handler import lambda_handler as soar_handler
    from judge.workflow_handler import lambda_handler as workflow_handler

    class FakeSoarTable:
        def __init__(self) -> None:
            self.items: Dict[str, Dict[str, Any]] = {}

        def update_item(self, Key: Dict[str, Any], **_kw: Any) -> Dict[str, Any]:
            item = self.items.setdefault(Key["submission_id"], {"hits": 0})
            item["hits"] += 1
            return {"Attributes": {"hits": item["hits"]}}

        def put_item(self, Item: Dict[str, Any]) -> Dict[str, Any]:
            self.items[Item["submission_id"]] = dict(Item)
            return {}

    monkeypatch.setenv("SNS_TOPIC_ARN", "arn:aws:sns:us-east-1:123:alerts")
    table = FakeSoarTable()
    sns = FakeSnsClient()
    ev = {"detail": {"user_id": 42, "nickname": "mallory", "problem_id": "P1", "language": "python"}}

    assert soar_handler(ev, ddb_table=table, sns_client=sns)["banned"] is False
    assert soar_handler(ev, ddb_table=table, sns_client=sns)["banned"] is False
    third = soar_handler(ev, ddb_table=table, sns_client=sns)
    assert third["banned"] is True and third["hits"] == 3
    assert "cooldown#42" in table.items
    assert len(sns.published) == 1 and "SOAR" in sns.published[0]["Subject"]

    digest = soar_handler({"action": "daily_digest"}, ddb_table=table, sns_client=sns)
    assert digest["sent"] is True and len(sns.published) == 2

    # Step Functions workflow handler: format check -> reference run -> finalize.
    s3 = FakeS3Client()
    s3.put_object(Bucket="assets-bkt", Key="testcases/P9/1.in", Body=b"5\n")
    s3.put_object(Bucket="assets-bkt", Key="testcases/P9/1.out", Body=b"10\n")
    fmt = workflow_handler({"action": "validate_format", "problem_id": "P9", "assets_bucket": "assets-bkt"}, s3_client=s3)
    assert fmt["valid"] is True and fmt["testcase_count"] == 1
    ref = workflow_handler(
        {
            "action": "run_reference",
            "problem_id": "P9",
            "assets_bucket": "assets-bkt",
            "reference_code": "print(int(input()) * 2)\n",
            "testcase_keys": fmt["testcase_keys"],
        },
        s3_client=s3,
    )
    assert ref["ok"] is True and ref["status"] == "ACCEPTED"
    fin = workflow_handler({"action": "finalize", "problem_id": "P9", "ok": True}, s3_client=s3, sns_client=sns)
    assert fin["published"] is True

    # Single-Lambda Verification Run: validate_problem runs format -> judge -> publish/quarantine atomically.
    ddb_wf = FakeDynamoTable()
    pub = workflow_handler(
        {
            "action": "validate_problem",
            "problem_id": "P9",
            "verification_id": "verif-ok",
            "assets_bucket": "assets-bkt",
            "reference_code": "print(int(input()) * 2)\n",
        },
        s3_client=s3,
        sns_client=sns,
        ddb_table=ddb_wf,
    )
    assert pub["published"] is True and pub["problem_status"] == "PUBLISHED"
    assert ddb_wf.items["probver#P9"]["problem_status"] == "PUBLISHED"

    quar = workflow_handler(
        {
            "action": "validate_problem",
            "problem_id": "P_MISSING",
            "verification_id": "verif-bad",
            "assets_bucket": "assets-bkt",
            "reference_code": "print(1)\n",
        },
        s3_client=s3,
        sns_client=sns,
        ddb_table=ddb_wf,
    )
    assert quar["published"] is False and quar["problem_status"] == "QUARANTINED"
    assert ddb_wf.items["probver#P_MISSING"]["problem_status"] == "QUARANTINED"

    # Direct synchronous Lambda 'run' mode (used by EC2 /api/run so zero user code runs on EC2).
    direct = lambda_handler({"mode": "run", "code": "print('Z' * 250)", "custom_input": ""})
    assert direct["status"] == "OK" and len(direct["stdout"]) == 250

    # Step Functions JS reference validation delegates to JudgeJsLambdaFunction.
    monkeypatch.setenv("JUDGE_JS_FN", "online-judge-judge-js")
    class FakeLambdaClient:
        def invoke(self, FunctionName: str, InvocationType: str, Payload: bytes) -> Dict[str, Any]:
            assert FunctionName == "online-judge-judge-js" and InvocationType == "RequestResponse"
            body = json.loads(Payload.decode("utf-8"))
            assert body["mode"] == "evaluate"
            return {"Payload": io.BytesIO(json.dumps({"status": "ACCEPTED", "passed": 1, "total": 1}).encode("utf-8"))}

    js_ref = workflow_handler(
        {
            "action": "run_reference",
            "problem_id": "P9",
            "assets_bucket": "assets-bkt",
            "reference_code": "console.log(Number(readInput().trim()) * 2);",
            "reference_language": "javascript",
            "testcase_keys": fmt["testcase_keys"],
        },
        s3_client=s3,
        lambda_client=FakeLambdaClient(),
    )
    assert js_ref["ok"] is True and js_ref["language"] == "javascript"


def test_direct_dynamodb_judge_sweeper_and_remaining_time_guard(monkeypatch):
    import time as _time
    from judge.soar_handler import lambda_handler as soar_handler

    db, s3, ddb, cw, sns, store = _setup_store()
    sqs = FakeSqsClient()
    store._sqs = sqs
    store._sqs_queues["python"] = "https://sqs.us-east-1.amazonaws.com/123/py"
    store._dlq_url = "https://sqs.us-east-1.amazonaws.com/123/dlq"

    # 1) Direct Judge -> DynamoDB persistence: no S3 results/*.json written, deferred RDS sync survives RDS outage.
    store.put_pending(
        submission_id="sub-direct-1",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="a, b = map(int, input().split())\nprint(a + b)\n",
    )
    sqs_ev = {"Records": [{"eventSource": "aws:sqs", "attributes": {"ApproximateReceiveCount": "1"}, "body": sqs.sent[-1]["MessageBody"]}]}
    assert lambda_handler(sqs_ev, s3_client=s3, ddb_table=ddb) == {"processed": 1}
    assert ("logs-bkt", "results/sub-direct-1.json") not in s3.objects
    assert ddb.items["sub-direct-1"]["status"] == "ACCEPTED"
    assert ddb.items["sub-direct-1"]["rds_synced"] is False

    # Simulate RDS outage during first poll -> user still gets ACCEPTED, rds_synced stays False until recovery.
    db.set_simulated_outage(30)
    st_during_outage = store.get_status("sub-direct-1")
    assert st_during_outage["status"] == "ACCEPTED" and st_during_outage["rds_synced"] is False
    db.set_simulated_outage(0)
    assert store.sync_unsynced_to_rds() == 1
    assert db.get_submission("sub-direct-1")["status"] == "ACCEPTED"
    assert len(cw.calls) == 1

    # 2) Remaining-time guard (< 4000ms) safely terminates with SYSTEM_ERROR before hard Lambda timeout.
    class ExpiringContext:
        def get_remaining_time_in_millis(self) -> int:
            return 2500

    store.put_pending(
        submission_id="sub-expiring",
        user_id=1,
        nickname="aws_student",
        problem_id="P1",
        code="a, b = map(int, input().split())\nprint(a + b)\n",
    )
    sqs_exp = {"Records": [{"eventSource": "aws:sqs", "attributes": {"ApproximateReceiveCount": "1"}, "body": sqs.sent[-1]["MessageBody"]}]}
    lambda_handler(sqs_exp, context=ExpiringContext(), s3_client=s3, ddb_table=ddb)
    assert ddb.items["sub-expiring"]["status"] == "SYSTEM_ERROR"

    # 3) 5-minute Sweeper terminates both DLQ messages and stale zombie PENDING items into SYSTEM_ERROR.
    store.put_pending(submission_id="sub-dlq-stuck", user_id=1, nickname="aws_student", problem_id="P1", code="print(1)\n")
    store.put_pending(submission_id="sub-zombie", user_id=1, nickname="aws_student", problem_id="P1", code="print(1)\n")
    ddb.items["sub-zombie"]["expires_at"] = int(_time.time()) + 86400 - 300  # created 300s ago (> 180s threshold)

    class FakeDlqSqs:
        def receive_message(self, **_kw: Any) -> Dict[str, Any]:
            return {"Messages": [{"Body": json.dumps({"submission_id": "sub-dlq-stuck", "language": "python", "problem_id": "P1", "code": "a,b=map(int,input().split())\nprint(a+b)\n", "force_failure": True}), "ReceiptHandle": "rh-1"}]}

    monkeypatch.setenv("SNS_TOPIC_ARN", "arn:aws:sns:us-east-1:123:alerts")
    sweep_res = soar_handler(
        {"action": "sweep", "dlq_url": "https://sqs.us-east-1.amazonaws.com/123/dlq"},
        ddb_table=ddb,
        sns_client=sns,
        sqs_client=FakeDlqSqs(),
    )
    assert sweep_res["dlq_recovered"] == ["sub-dlq-stuck"]
    assert sweep_res["zombie_recovered"] == ["sub-zombie"]
    assert ddb.items["sub-dlq-stuck"]["status"] == "SYSTEM_ERROR"
    assert ddb.items["sub-zombie"]["status"] == "SYSTEM_ERROR"
    assert len(sns.published) == 1 and "Sweeper" in sns.published[0]["Subject"]

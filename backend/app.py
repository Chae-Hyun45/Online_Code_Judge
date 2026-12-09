"""FastAPI Web API for the Isolated Sandbox Online Code Judge."""

import json
import os
import random
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import uuid
from collections import deque
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Deque, Dict, List, Literal, Optional

from fastapi import Body, Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import FileResponse, JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from backend.auth import (
    DEMO_USER,
    DEMO_USERS,
    DEMO_USERS_BY_KEY,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from backend.db import Database, DatabasePoolExhaustedError, DatabaseUnavailableError
from backend.plagiarism import detect_plagiarism_pairs
from backend.problems_seed import get_presets_for_problem, get_starter_code_js
from backend.store import (
    DynamoSubmissionStore,
    JS_SANDBOX_SCRIPT,
    LocalSubmissionStore,
    SUPPORTED_LANGUAGES,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_HTML = ROOT_DIR / "frontend" / "index.html"
TESTCASES_DIR = ROOT_DIR / "testcases"

bearer_scheme = HTTPBearer(auto_error=False)


class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(..., min_length=8, max_length=128)
    nickname: str = Field(..., min_length=2, max_length=64)


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)


class SubmitRequest(BaseModel):
    problem_id: str = Field(..., min_length=1, max_length=16)
    code: str = Field(..., min_length=1, max_length=16_384)
    language: Literal["python", "javascript"] = "python"


class RunCodeRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=16_384)
    language: Literal["python", "javascript"] = "python"
    custom_input: str = Field("", max_length=16_384)


class ContestCreateRequest(BaseModel):
    id: str = Field(..., pattern=r"^[A-Z0-9_-]{2,32}$")
    title: str = Field(..., min_length=2, max_length=128)
    description: str = Field("", max_length=2_000)
    problem_ids: List[str] = Field(..., min_length=1, max_length=10)
    duration_minutes: int = Field(120, ge=5, le=1440)
    penalty_minutes: int = Field(20, ge=0, le=60)


class StressRequest(BaseModel):
    duration_sec: int = Field(25, ge=5, le=60)
    workers: int = Field(2, ge=1, le=4)


class RdsOutageRequest(BaseModel):
    duration_sec: float = Field(30.0, ge=0.0, le=120.0)


class DlqPoisonRequest(BaseModel):
    problem_id: str = Field("P1", min_length=1, max_length=16)
    language: Literal["python", "javascript"] = "python"


class LimitResetRequest(BaseModel):
    user_id: Optional[int] = Field(None, ge=1)


class DemoLoginRequest(BaseModel):
    account: Optional[str] = Field(None, max_length=64)


class TestcaseIn(BaseModel):
    input: str = Field(..., max_length=65_536)
    output: str = Field(..., min_length=1, max_length=65_536)


class ProblemCreateRequest(BaseModel):
    # Uppercase id only: it becomes an S3 key / local dir name, so no path characters allowed.
    id: str = Field(..., pattern=r"^[A-Z][A-Z0-9_]{1,15}$")
    title: str = Field(..., min_length=1, max_length=128)
    difficulty: str = Field("Easy", min_length=1, max_length=32)
    description: str = Field(..., min_length=1, max_length=8_000)
    input_format: str = Field("", max_length=2_000)
    output_format: str = Field("", max_length=2_000)
    sample_input: str = Field("", max_length=2_000)
    sample_output: str = Field("", max_length=2_000)
    time_limit_ms: int = Field(3000, ge=500, le=10_000)
    starter_code: str = Field("", max_length=16_384)
    testcases: List[TestcaseIn] = Field(..., min_length=1, max_length=20)
    reference_code: str = Field(..., min_length=1, max_length=16_384)
    reference_language: Literal["python", "javascript"] = "python"


def _host_metrics() -> Dict[str, Any]:
    """Collect lightweight host CPU load and Linux memory usage using stdlib only."""
    cpu_count = os.cpu_count() or 1
    try:
        load_1m = round(os.getloadavg()[0], 2)
    except (AttributeError, OSError):
        load_1m = 0.0
    cpu_pressure_pct = min(100.0, round((load_1m / cpu_count) * 100.0, 1))
    mem_used_pct: Optional[float] = None
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        try:
            vals: Dict[str, int] = {}
            for line in meminfo.read_text(encoding="utf-8").splitlines():
                if line.startswith(("MemTotal:", "MemAvailable:")):
                    parts = line.split()
                    vals[parts[0].rstrip(":")] = int(parts[1])
            total = vals.get("MemTotal", 0)
            avail = vals.get("MemAvailable", 0)
            if total > 0:
                mem_used_pct = round(((total - avail) / total) * 100.0, 1)
        except Exception:
            mem_used_pct = None
    return {
        "cpu_count": cpu_count,
        "load_avg_1m": load_1m,
        "cpu_pressure_pct": cpu_pressure_pct,
        "mem_used_pct": mem_used_pct,
    }


def _load_aws_secrets(secret_id: str, region: Optional[str]) -> Dict[str, str]:
    import boto3  # type: ignore

    client = boto3.client("secretsmanager", region_name=region) if region else boto3.client("secretsmanager")
    resp = client.get_secret_value(SecretId=secret_id)
    raw = resp.get("SecretString") or "{}"
    data = json.loads(raw)
    return {str(k): str(v) for k, v in data.items()}


def _load_aws_ssm_config(prefix: str, region: Optional[str]) -> Dict[str, str]:
    import boto3  # type: ignore

    client = boto3.client("ssm", region_name=region) if region else boto3.client("ssm")
    clean_prefix = prefix.rstrip("/")
    names = [
        f"{clean_prefix}/db-host",
        f"{clean_prefix}/db-name",
        f"{clean_prefix}/db-user",
    ]
    resp = client.get_parameters(Names=names, WithDecryption=True)
    return {p["Name"].split("/")[-1]: p["Value"] for p in resp.get("Parameters", [])}


def _imds_metadata() -> Dict[str, str]:
    """Query EC2 IMDSv2 with a short timeout; fall back to local hostname."""
    hostname = socket.gethostname()
    result = {
        "instance_id": hostname,
        "hostname": hostname,
        "private_ip": "127.0.0.1",
        "az": "local",
    }
    try:
        token_req = urllib.request.Request(
            "http://169.254.169.254/latest/api/token",
            method="PUT",
            headers={"X-aws-ec2-metadata-token-ttl-seconds": "60"},
        )
        with urllib.request.urlopen(token_req, timeout=0.3) as resp:
            token = resp.read().decode("utf-8")

        def _get(path: str) -> str:
            req = urllib.request.Request(
                f"http://169.254.169.254/latest/meta-data/{path}",
                headers={"X-aws-ec2-metadata-token": token},
            )
            with urllib.request.urlopen(req, timeout=0.3) as r:
                return r.read().decode("utf-8").strip()

        result["instance_id"] = _get("instance-id")
        result["private_ip"] = _get("local-ipv4")
        result["az"] = _get("placement/availability-zone")
    except Exception:
        pass
    return result


def create_app(
    local_mode: Optional[bool] = None,
    sqlite_path: Optional[str] = None,
    judge_timeout_sec: float = 3.0,
) -> FastAPI:
    default_local = "1" if ("SSM_PREFIX" not in os.environ and "DDB_TABLE" not in os.environ) else "0"
    is_local = (
        local_mode if local_mode is not None else os.environ.get("LOCAL_MODE", default_local) == "1"
    )
    region = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION")

    config_source = "local"
    ssm_prefix = os.environ.get("SSM_PREFIX", "/online-judge")
    secret_arn = os.environ.get("SECRET_ARN", "")
    sqs_python_url = os.environ.get("SQS_PYTHON_QUEUE_URL", "")
    sqs_js_url = os.environ.get("SQS_JS_QUEUE_URL", "")
    dlq_url = os.environ.get("DLQ_URL", "")
    db_pool_max = int(os.environ.get("DB_POOL_MAX", "8"))
    db_host_display = "sqlite"
    ddb_table_display = "local-memory"
    assets_bucket_display = "local/testcases"
    logs_bucket_display = "local-disabled"

    if is_local:
        jwt_secret = os.environ.get("JWT_SECRET", "local-dev-jwt-secret-key")
        db = Database(
            local_mode=True,
            sqlite_path=sqlite_path or ":memory:",
            max_connections=db_pool_max,
        )
        store: Any = LocalSubmissionStore(
            db=db,
            testcases_dir=Path(os.environ.get("LOCAL_TESTCASES_DIR") or TESTCASES_DIR),
            timeout_sec=judge_timeout_sec,
        )
    else:
        secret_cfg: Dict[str, str] = {}
        ssm_cfg: Dict[str, str] = {}
        if secret_arn:
            try:
                secret_cfg = _load_aws_secrets(secret_arn, region)
            except Exception as exc:
                print(f"[WARN] Secrets Manager load skipped ({exc}); falling back to SSM/env")
        try:
            ssm_cfg = _load_aws_ssm_config(ssm_prefix, region)
        except Exception as exc:
            print(f"[WARN] SSM load skipped ({exc}); using environment fallback")
        if secret_cfg and ssm_cfg:
            config_source = "secrets-manager+ssm"
        elif secret_cfg:
            config_source = "secrets-manager"
        elif ssm_cfg:
            config_source = "ssm"
        else:
            config_source = "env-fallback"

        jwt_secret = secret_cfg.get("jwt-secret") or ssm_cfg.get("jwt-secret") or os.environ["JWT_SECRET"]
        db_host_display = ssm_cfg.get("db-host") or os.environ["DB_HOST"]
        db = Database(
            local_mode=False,
            max_connections=db_pool_max,
            mysql_cfg={
                "host": db_host_display,
                "database": ssm_cfg.get("db-name") or os.environ["DB_NAME"],
                "user": ssm_cfg.get("db-user") or os.environ["DB_USER"],
                "password": secret_cfg.get("db-password") or ssm_cfg.get("db-password") or os.environ["DB_PASSWORD"],
            },
        )
        ddb_table_display = os.environ.get("DDB_TABLE", "JudgeSubmissions")
        assets_bucket_display = os.environ.get("ASSETS_BUCKET", "")
        logs_bucket_display = os.environ.get("LOGS_BUCKET", "")
        store = DynamoSubmissionStore(
            table_name=ddb_table_display,
            region=region,
            db=db,
            assets_bucket=assets_bucket_display,
            logs_bucket=logs_bucket_display,
            sqs_python_queue_url=sqs_python_url,
            sqs_js_queue_url=sqs_js_url,
            dlq_url=dlq_url,
            sns_topic_arn=os.environ.get("SNS_TOPIC_ARN", ""),
            enable_direct_sns=os.environ.get("ENABLE_EC2_DIRECT_ALERT", "0") == "1",
            enable_bg_reconcile=False,  # Judge Lambdas write verdicts directly to DynamoDB.
            cw_namespace=os.environ.get("CW_NAMESPACE", "OnlineJudge"),
        )

    stress_lock = threading.Lock()
    stress_state: Dict[str, Any] = {"procs": [], "ends_at": 0.0, "workers": 0}

    def _stop_stress_locked() -> int:
        procs: List[subprocess.Popen[Any]] = stress_state["procs"]
        stopped = 0
        for p in procs:
            if p.poll() is None:
                try:
                    p.terminate()
                    p.wait(timeout=2)
                except Exception:
                    try:
                        p.kill()
                    except Exception:
                        pass
                stopped += 1
        stress_state["procs"] = []
        stress_state["ends_at"] = 0.0
        stress_state["workers"] = 0
        return stopped

    def _stress_snapshot() -> Dict[str, Any]:
        with stress_lock:
            alive = [p for p in stress_state["procs"] if p.poll() is None]
            stress_state["procs"] = alive
            remaining = max(0, int(round(stress_state["ends_at"] - time.monotonic()))) if alive else 0
            if not alive:
                stress_state["ends_at"] = 0.0
                stress_state["workers"] = 0
            return {
                "enabled": os.environ.get("ENABLE_DEMO_TOOLS", "1") == "1",
                "active": bool(alive),
                "workers": len(alive),
                "remaining_sec": remaining,
            }

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        try:
            db.init_db()
        except DatabaseUnavailableError as exc:
            print(f"[WARN] Starting in Degraded Mode (RDS init deferred): {exc}")
        try:
            yield
        finally:
            with stress_lock:
                _stop_stress_locked()

    application = FastAPI(title="Online Code Judge API", lifespan=lifespan)
    application.state.db = db
    application.state.store = store
    application.state.jwt_secret = jwt_secret
    application.state.is_local = is_local
    submit_rate_limit = int(os.environ.get("SUBMIT_RATE_LIMIT_PER_MIN", "20"))
    max_inflight = int(os.environ.get("MAX_INFLIGHT_REQUESTS", "64"))
    inflight_lock = threading.Lock()
    inflight_count = {"n": 0, "shed_503": 0, "rate_429": 0}
    rate_lock = threading.Lock()
    rate_windows: Dict[int, Deque[float]] = {}
    admin_emails = {
        e.strip().lower()
        for e in os.environ.get("ADMIN_EMAILS", DEMO_USER["email"]).split(",")
        if e.strip()
    }

    @application.exception_handler(DatabasePoolExhaustedError)
    async def handle_db_pool_exhausted(_req: Request, exc: DatabasePoolExhaustedError):
        with inflight_lock:
            inflight_count["shed_503"] += 1
        return JSONResponse(
            status_code=503,
            content={"detail": str(exc), "degraded_mode": True},
            headers={"Retry-After": "2"},
        )

    @application.exception_handler(DatabaseUnavailableError)
    async def handle_db_unavailable(_req: Request, exc: DatabaseUnavailableError):
        return JSONResponse(
            status_code=503,
            content={"detail": f"관계형 DB 일시 제한 상태(Degraded Mode): {exc}", "degraded_mode": True},
            headers={"Retry-After": "3"},
        )

    @application.middleware("http")
    async def load_shedding_middleware(request: Request, call_next: Any):
        # Always allow lightweight ALB health checks through so healthy instances are not terminated.
        if request.url.path == "/api/health" and request.query_params.get("deep") != "1":
            return await call_next(request)
        if max_inflight > 0:
            with inflight_lock:
                if inflight_count["n"] >= max_inflight:
                    inflight_count["shed_503"] += 1
                    return JSONResponse(
                        status_code=503,
                        content={"detail": "서버 동시 요청 상한 초과(과부하 보호). 잠시 후 다시 시도하세요."},
                        headers={"Retry-After": "2"},
                    )
                inflight_count["n"] += 1
        try:
            return await call_next(request)
        finally:
            if max_inflight > 0:
                with inflight_lock:
                    inflight_count["n"] = max(0, inflight_count["n"] - 1)

    def _record_429() -> None:
        with inflight_lock:
            inflight_count["rate_429"] += 1

    def _enforce_submit_rate_limit(user_id: int) -> None:
        if submit_rate_limit <= 0:
            return
        detail = f"요청이 너무 많습니다. 분당 최대 {submit_rate_limit}회 제출할 수 있습니다."
        shared = getattr(application.state.store, "consume_rate_token", None)
        if shared is not None:
            allowed = shared(user_id, submit_rate_limit)
            if allowed is False:
                _record_429()
                raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=detail)
            if allowed:
                return
        now = time.monotonic()
        with rate_lock:
            window = rate_windows.setdefault(user_id, deque())
            while window and now - window[0] >= 60.0:
                window.popleft()
            if len(window) >= submit_rate_limit:
                _record_429()
                raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=detail)
            window.append(now)

    def _issue_user_token(user: Dict[str, Any]) -> str:
        return create_access_token(
            {
                "user_id": int(user["id"]),
                "email": str(user["email"]).lower(),
                "nickname": str(user["nickname"]),
            },
            application.state.jwt_secret,
        )

    def get_current_user(
        creds: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    ) -> Dict[str, Any]:
        if creds is None or not creds.credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="로그인이 필요합니다.",
            )
        try:
            claims = decode_access_token(creds.credentials, application.state.jwt_secret)
            user_id = int(claims["user_id"])
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="유효하지 않거나 만료된 토큰입니다.",
            )
        # Stateless JWT fast-path: eliminates per-request RDS lookups and keeps /api/submit & /api/run alive in Degraded Mode.
        if claims.get("email") and claims.get("nickname"):
            return {
                "id": user_id,
                "email": str(claims["email"]).lower(),
                "nickname": str(claims["nickname"]),
            }
        try:
            user = application.state.db.get_user_by_id(user_id)
        except DatabaseUnavailableError:
            return {"id": user_id, "email": f"user{user_id}@degraded.local", "nickname": str(claims.get("nickname") or f"user_{user_id}")}
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="사용자를 찾을 수 없습니다.",
            )
        return user

    def _require_admin(user: Dict[str, Any]) -> None:
        if str(user.get("email") or "").lower() not in admin_emails:
            raise HTTPException(status_code=403, detail="관리자 권한이 필요합니다.")

    def _auth_payload(user: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "token": _issue_user_token(user),
            "user": {
                "id": user["id"],
                "email": user["email"],
                "nickname": user["nickname"],
                "is_admin": str(user.get("email") or "").lower() in admin_emails,
            },
        }

    @application.get("/api/health")
    def health(deep: bool = False):
        mode = "local" if application.state.is_local else "aws"
        if not deep:
            return {"status": "ok", "mode": mode}
        t0 = time.monotonic()
        try:
            stats = application.state.db.get_system_stats()
            db_latency_ms = round((time.monotonic() - t0) * 1000, 1)
            return {
                "status": "ok",
                "mode": mode,
                "db": {
                    "connected": True,
                    "latency_ms": db_latency_ms,
                    "total_submissions": stats["total_submissions"],
                    "pool": application.state.db.pool_and_circuit_status(),
                },
                "cache": application.state.db.cache.snapshot(),
                "host": _host_metrics(),
                "inflight_requests": inflight_count["n"],
                "max_inflight": max_inflight,
            }
        except Exception as exc:
            return JSONResponse(
                status_code=503,
                content={
                    "status": "degraded",
                    "mode": mode,
                    "db": {
                        "connected": False,
                        "error": str(exc),
                        "pool": application.state.db.pool_and_circuit_status(),
                    },
                    "cache": application.state.db.cache.snapshot(),
                    "host": _host_metrics(),
                },
            )

    @application.get("/api/whoami")
    def whoami(request: Request) -> Dict[str, Any]:
        info: Dict[str, Any] = _imds_metadata()
        info["client_ip"] = request.client.host if request.client else "unknown"
        info.update(_host_metrics())
        return info

    @application.get("/api/system/status")
    def system_status() -> Dict[str, Any]:
        imds = _imds_metadata()
        host = _host_metrics()
        t0 = time.monotonic()
        db_ok = True
        db_latency_ms = 0.0
        stats: Dict[str, Any] = {
            "total_submissions": 0,
            "accepted_submissions": 0,
            "acceptance_rate": 0.0,
            "security_blocked": 0,
            "timeout_count": 0,
            "total_users": 0,
            "total_problems": 0,
        }
        try:
            stats = application.state.db.get_system_stats()
            db_latency_ms = round((time.monotonic() - t0) * 1000, 1)
        except Exception:
            db_ok = False

        queue_metrics = application.state.store.get_queue_metrics()
        pool_info = application.state.db.pool_and_circuit_status()
        return {
            "mode": "local" if application.state.is_local else "aws",
            "degraded_mode": not db_ok,
            "ec2": {
                **imds,
                **host,
                "inflight_requests": inflight_count["n"],
                "max_inflight": max_inflight,
            },
            "rds": {
                "host": db_host_display,
                "connected": db_ok,
                "degraded_mode": not db_ok,
                "latency_ms": db_latency_ms,
                "pool": pool_info,
                "stats": stats,
            },
            "cache": application.state.db.cache.snapshot(),
            "dynamodb": {
                "table": ddb_table_display,
                "mode": getattr(application.state.store, "ddb_mode", "local-memory"),
                "direct_judge_write": True,
            },
            "s3": {
                "assets_bucket": assets_bucket_display,
                "logs_bucket": logs_bucket_display,
            },
            "ssm": {
                "prefix": ssm_prefix,
                "secret_configured": bool(secret_arn),
                "config_source": config_source,
            },
            "sqs": {
                "enabled": bool(sqs_python_url or sqs_js_url) or application.state.is_local,
                "python_queue": bool(sqs_python_url) or application.state.is_local,
                "javascript_queue": bool(sqs_js_url) or application.state.is_local,
                "dlq_configured": bool(dlq_url) or application.state.is_local,
                "queues": queue_metrics,
            },
            "defense": {
                "shed_503_count": inflight_count["shed_503"],
                "rate_429_count": inflight_count["rate_429"],
                "lambda_concurrency_bulkhead": {
                    "python_sqs": 4,
                    "javascript_sqs": 4,
                    "interactive_headroom": 2,
                    "account_cap": 10,
                },
            },
            "sandbox": {
                "allowed_modules_count": 20,
                "timeout_sec": judge_timeout_sec,
                "memory_limit_mb": 256,
                "max_output_kb": 64,
                "max_code_kb": 16,
                "rate_limit_per_min": submit_rate_limit,
                "supported_languages": list(SUPPORTED_LANGUAGES),
            },
            "stress": _stress_snapshot(),
        }

    @application.post("/api/demo/stress")
    def start_demo_stress(
        body: StressRequest,
        _user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        if os.environ.get("ENABLE_DEMO_TOOLS", "1") != "1":
            raise HTTPException(status_code=403, detail="데모 부하 도구가 비활성화되어 있습니다.")
        worker_count = min(body.workers, max(1, min(os.cpu_count() or 2, 4)))
        burn_script = (
            "import time; "
            f"end = time.monotonic() + {int(body.duration_sec)}; "
            "x = 0\n"
            "while time.monotonic() < end:\n"
            "    x = (x + 1) & 0xFFFF\n"
        )
        with stress_lock:
            _stop_stress_locked()
            procs = [subprocess.Popen([sys.executable, "-c", burn_script]) for _ in range(worker_count)]
            stress_state["procs"] = procs
            stress_state["ends_at"] = time.monotonic() + body.duration_sec
            stress_state["workers"] = worker_count
        imds = _imds_metadata()
        return {
            "active": True,
            "duration_sec": body.duration_sec,
            "workers": worker_count,
            "instance_id": imds["instance_id"],
            "az": imds["az"],
        }

    @application.delete("/api/demo/stress")
    def stop_demo_stress(
        _user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        if os.environ.get("ENABLE_DEMO_TOOLS", "1") != "1":
            raise HTTPException(status_code=403, detail="데모 부하 도구가 비활성화되어 있습니다.")
        with stress_lock:
            stopped = _stop_stress_locked()
        return {"active": False, "stopped": stopped}

    @application.post("/api/admin/chaos/rds-outage")
    def admin_simulate_rds_outage(
        body: RdsOutageRequest,
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        _require_admin(user)
        if os.environ.get("ENABLE_DEMO_TOOLS", "1") != "1":
            raise HTTPException(status_code=403, detail="데모 장애 도구가 비활성화되어 있습니다.")
        application.state.db.cache.clear()
        state = application.state.db.set_simulated_outage(body.duration_sec)
        replayed = 0
        if body.duration_sec <= 0:
            replayed = application.state.store.sync_unsynced_to_rds()
            application.state.store.sync_problem_verifications()
        return {"pool": state, "replayed_submissions": replayed}

    @application.post("/api/admin/chaos/dlq-poison", status_code=status.HTTP_202_ACCEPTED)
    def admin_inject_dlq_poison(
        body: DlqPoisonRequest,
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        _require_admin(user)
        if os.environ.get("ENABLE_DEMO_TOOLS", "1") != "1":
            raise HTTPException(status_code=403, detail="데모 장애 도구가 비활성화되어 있습니다.")
        problem = application.state.db.get_problem(body.problem_id, include_unpublished=True)
        if not problem:
            raise HTTPException(status_code=404, detail="존재하지 않는 문제입니다.")
        presets = get_presets_for_problem(body.problem_id, body.language)
        code = (
            presets[0]["code"]
            if presets
            else (
                get_starter_code_js(body.problem_id)
                if body.language == "javascript"
                else str(problem.get("starter_code") or "print(0)\n")
            )
        )
        submission_id = f"dlq-{uuid.uuid4().hex[:24]}"
        application.state.store.put_pending(
            submission_id=submission_id,
            user_id=int(user["id"]),
            nickname=user["nickname"],
            problem_id=body.problem_id,
            code=code,
            language=body.language,
            force_failure=True,
        )
        return {
            "submission_id": submission_id,
            "problem_id": body.problem_id,
            "language": body.language,
            "status": "PENDING",
            "poison_injected": True,
        }

    @application.post("/api/admin/dlq/redrive")
    def admin_redrive_dlq(
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        _require_admin(user)
        result = application.state.store.redrive_dlq(max_messages=10)
        return result

    @application.post("/api/admin/rds/sync")
    def admin_sync_rds(
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        _require_admin(user)
        synced_subs = application.state.store.sync_unsynced_to_rds()
        synced_probs = application.state.store.sync_problem_verifications()
        return {"synced_submissions": synced_subs, "synced_problems": synced_probs}

    @application.post("/api/admin/limits/reset")
    def admin_reset_user_limits(
        body: Optional[LimitResetRequest] = None,
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        _require_admin(user)
        target_uid = int(body.user_id) if (body and body.user_id is not None) else int(user["id"])
        with rate_lock:
            rate_windows.pop(target_uid, None)
        clear_fn = getattr(application.state.store, "clear_user_limits", None)
        res = clear_fn(target_uid) if clear_fn else {"user_id": target_uid, "cleared_keys": 0}
        return {"reset": True, **res}

    @application.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
    def register(body: RegisterRequest) -> Dict[str, Any]:
        email = body.email.strip().lower()
        nickname = body.nickname.strip()
        if application.state.db.get_user_by_email(email):
            raise HTTPException(status_code=409, detail="이미 가입된 이메일입니다.")
        user = application.state.db.create_user(email, hash_password(body.password), nickname)
        return _auth_payload(user)

    @application.post("/api/auth/login")
    def login(body: LoginRequest) -> Dict[str, Any]:
        email = body.email.strip().lower()
        user = application.state.db.get_user_by_email(email)
        if not user or not verify_password(body.password, user["password_hash"]):
            raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")
        return _auth_payload(user)

    @application.post("/api/auth/demo")
    def demo_login(
        account: Optional[str] = None,
        body: Optional[DemoLoginRequest] = Body(default=None),
    ) -> Dict[str, Any]:
        if os.environ.get("ENABLE_DEMO_LOGIN", "1") != "1":
            raise HTTPException(status_code=403, detail="데모 로그인이 비활성화되어 있습니다.")
        selected_key = ((body.account if body and body.account else account) or "student").strip().lower()
        target = DEMO_USERS_BY_KEY.get(selected_key) or next(
            (u for u in DEMO_USERS if u["email"].lower() == selected_key),
            None,
        )
        if not target:
            raise HTTPException(status_code=404, detail="존재하지 않는 데모 계정입니다.")
        try:
            user = application.state.db.get_user_by_email(target["email"])
        except DatabaseUnavailableError:
            # Stateless demo fallback keeps live demos functional even during simulated RDS outage.
            user = {
                "id": DEMO_USERS.index(target) + 1,
                "email": target["email"],
                "nickname": target["nickname"],
            }
        if not user:
            raise HTTPException(status_code=500, detail="데모 계정이 초기화되지 않았습니다.")
        return _auth_payload(user)

    @application.get("/api/problems")
    def list_problems(
        creds: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    ) -> List[Dict[str, Any]]:
        application.state.store.sync_problem_verifications()
        problems = application.state.db.list_problems_with_stats(include_unpublished=False)
        user_states: Dict[str, str] = {}
        if creds and creds.credentials:
            try:
                claims = decode_access_token(creds.credentials, application.state.jwt_secret)
                user_states = application.state.db.get_user_problem_states(int(claims["user_id"]))
            except Exception:
                user_states = {}
        for p in problems:
            p["user_state"] = user_states.get(str(p["id"]))
        return problems

    @application.get("/api/admin/problems")
    def list_admin_problems(
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> List[Dict[str, Any]]:
        _require_admin(user)
        application.state.store.sync_problem_verifications()
        return application.state.db.list_problems_with_stats(include_unpublished=True)

    @application.get("/api/problems/{problem_id}")
    def get_problem(problem_id: str) -> Dict[str, Any]:
        application.state.store.sync_problem_verifications(problem_id)
        problem = application.state.db.get_problem(problem_id, include_unpublished=False)
        if not problem:
            raise HTTPException(status_code=404, detail="문제를 찾을 수 없습니다.")
        problem = dict(problem)
        problem["starter_code_js"] = get_starter_code_js(problem_id)
        problem["presets"] = get_presets_for_problem(problem_id, "python")
        problem["presets_by_language"] = {
            lang: get_presets_for_problem(problem_id, lang) for lang in SUPPORTED_LANGUAGES
        }
        return problem

    @application.post("/api/run")
    def run_custom_code(
        body: RunCodeRequest,
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        """Execute a Test Run against custom stdin inside isolated Lambda (AWS) or local sandbox (no DB save)."""
        _enforce_submit_rate_limit(int(user["id"]))
        cooldown = application.state.store.check_user_cooldown(int(user["id"]))
        if cooldown:
            raise HTTPException(
                status_code=403,
                detail=f"보안 정책 반복 위반으로 {cooldown}초간 실행이 제한되었습니다 (SOAR 자동 차단).",
            )
        if not application.state.is_local:
            fn_name = os.environ.get(
                "JUDGE_JS_FN" if body.language == "javascript" else "JUDGE_PY_FN",
                "",
            )
            if not fn_name:
                raise HTTPException(status_code=503, detail="실행용 격리 Lambda 함수가 설정되지 않았습니다.")
            import boto3  # type: ignore

            lam = boto3.client("lambda", region_name=region) if region else boto3.client("lambda")
            encoded_payload = json.dumps({
                "mode": "run",
                "code": body.code,
                "custom_input": body.custom_input,
                "timeout_sec": judge_timeout_sec,
            }).encode("utf-8")
            last_exc: Optional[Exception] = None
            for attempt in range(2):
                try:
                    resp = lam.invoke(
                        FunctionName=fn_name,
                        InvocationType="RequestResponse",
                        Payload=encoded_payload,
                    )
                    raw_out = resp["Payload"].read().decode("utf-8")
                    if resp.get("FunctionError"):
                        raise RuntimeError(f"Lambda FunctionError: {raw_out[:200]}")
                    return json.loads(raw_out)
                except Exception as exc:
                    last_exc = exc
                    if attempt == 0:
                        time.sleep(0.25 + random.uniform(0.0, 0.15))
            with inflight_lock:
                inflight_count["shed_503"] += 1
            return JSONResponse(
                status_code=503,
                headers={"Retry-After": "2"},
                content={
                    "detail": f"실시간 실행 슬롯(Lambda Bulkhead)이 일시 포화 상태입니다. 잠시 후 다시 시도해 주세요 ({type(last_exc).__name__})."
                },
            )

        if body.language == "javascript":
            payload = json.dumps({
                "mode": "run",
                "code": body.code,
                "custom_input": body.custom_input,
                "timeout_sec": judge_timeout_sec,
            })
            try:
                proc = subprocess.run(
                    ["node", str(JS_SANDBOX_SCRIPT)],
                    input=payload,
                    text=True,
                    capture_output=True,
                    timeout=max(6.0, judge_timeout_sec + 3.0),
                )
                return json.loads(proc.stdout)
            except Exception as exc:
                return {"status": "RUNTIME_ERROR", "stdout": "", "error": f"Node.js 실행 오류: {exc}", "elapsed_ms": 0}

        from judge.sandbox import run_custom_input

        return run_custom_input(body.code, body.custom_input, timeout_sec=judge_timeout_sec)

    @application.post("/api/admin/problems", status_code=status.HTTP_201_CREATED)
    def create_problem(
        body: ProblemCreateRequest,
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        _require_admin(user)
        if application.state.db.get_problem(body.id, include_unpublished=True):
            raise HTTPException(status_code=409, detail="이미 존재하는 문제 ID입니다.")
        _enforce_submit_rate_limit(int(user["id"]))
        problem = body.model_dump(exclude={"testcases", "reference_code", "reference_language"})
        # Upload testcases first, then register as VALIDATING (hidden from contestants until Verification Run succeeds).
        application.state.store.save_testcases(body.id, [tc.model_dump() for tc in body.testcases])
        application.state.db.create_problem(problem, status="VALIDATING")

        verification_id = f"verif-{uuid.uuid4().hex[:24]}"
        workflow_fn = os.environ.get("PROBLEM_WORKFLOW_FN", "")
        problem_status = "VALIDATING"

        if workflow_fn and not application.state.is_local:
            application.state.store.put_pending_verification(
                verification_id=verification_id,
                user_id=int(user["id"]),
                problem_id=body.id,
                language=body.reference_language,
            )
            try:
                import boto3  # type: ignore

                lam = boto3.client("lambda", region_name=region) if region else boto3.client("lambda")
                resp = lam.invoke(
                    FunctionName=workflow_fn,
                    InvocationType="RequestResponse",
                    Payload=json.dumps({
                        "action": "validate_problem",
                        "problem_id": body.id,
                        "verification_id": verification_id,
                        "assets_bucket": assets_bucket_display,
                        "reference_code": body.reference_code,
                        "reference_language": body.reference_language,
                    }).encode("utf-8"),
                )
                wf_out = json.loads(resp["Payload"].read().decode("utf-8"))
                application.state.store.sync_problem_verifications(body.id)
                problem_status = str(wf_out.get("problem_status") or "QUARANTINED")
            except Exception as exc:
                application.state.db.update_problem_status(body.id, "QUARANTINED")
                problem_status = "QUARANTINED"
                print(f"[WARN] Verification Lambda invoke failed, problem quarantined: {exc}")
        elif hasattr(application.state.store, "run_verification_local"):
            rec = application.state.store.run_verification_local(
                verification_id=verification_id,
                user_id=int(user["id"]),
                problem_id=body.id,
                reference_code=body.reference_code,
                language=body.reference_language,
            )
            problem_status = str(rec.get("problem_status") or "PUBLISHED")
        else:
            from judge.workflow_handler import lambda_handler as wf_handler

            wf_out = wf_handler({
                "action": "validate_problem",
                "problem_id": body.id,
                "verification_id": verification_id,
                "assets_bucket": assets_bucket_display,
                "reference_code": body.reference_code,
                "reference_language": body.reference_language,
            })
            application.state.store.sync_problem_verifications(body.id)
            problem_status = str(wf_out.get("problem_status") or "QUARANTINED")

        return {
            "problem_id": body.id,
            "problem_status": problem_status,
            "testcase_count": len(body.testcases),
            "verification_id": verification_id,
            "validation_submission_id": verification_id,
        }

    @application.post("/api/submit", status_code=status.HTTP_202_ACCEPTED)
    def submit_code(
        body: SubmitRequest,
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        cooldown = application.state.store.check_user_cooldown(int(user["id"]))
        if cooldown:
            raise HTTPException(
                status_code=403,
                detail=f"보안 정책 반복 위반으로 {cooldown}초간 제출이 제한되었습니다 (SOAR 자동 차단).",
            )
        _enforce_submit_rate_limit(int(user["id"]))
        problem = application.state.db.get_problem(body.problem_id, include_unpublished=False)
        if not problem:
            raise HTTPException(status_code=404, detail="존재하지 않거나 비공개(검증/격리) 상태인 문제입니다.")
        submission_id = uuid.uuid4().hex
        application.state.store.put_pending(
            submission_id=submission_id,
            user_id=int(user["id"]),
            nickname=user["nickname"],
            problem_id=body.problem_id,
            code=body.code,
            language=body.language,
        )
        q = application.state.store.get_queue_metrics()
        return {
            "submission_id": submission_id,
            "language": body.language,
            "status": "PENDING",
            "queue_depth": q["total_backlog"],
            "suggested_poll_ms": q["suggested_poll_ms"],
        }

    @application.get("/api/status/{submission_id}")
    def submission_status(
        submission_id: str,
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        item = application.state.store.get_status(submission_id)
        if not item:
            raise HTTPException(status_code=404, detail="제출 정보를 찾을 수 없습니다.")
        owner_id = item.get("user_id")
        if owner_id is not None and int(owner_id) != int(user["id"]):
            raise HTTPException(status_code=403, detail="본인의 제출 결과만 조회할 수 있습니다.")
        if item.get("status") == "ACCEPTED" and item.get("problem_id") and not item.get("is_verification"):
            try:
                item["percentile"] = application.state.db.get_runtime_percentile(
                    str(item["problem_id"]),
                    int(item.get("max_time_ms") or 0),
                )
            except DatabaseUnavailableError:
                pass
        return item

    @application.get("/api/submissions/{submission_id}")
    def submission_detail(
        submission_id: str,
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        row = application.state.db.get_submission(submission_id)
        if not row:
            raise HTTPException(status_code=404, detail="제출 기록을 찾을 수 없습니다.")
        is_admin = str(user.get("email") or "").lower() in admin_emails
        if int(row["user_id"]) != int(user["id"]) and not is_admin:
            raise HTTPException(status_code=403, detail="본인의 제출 코드만 조회할 수 있습니다.")
        if row.get("status") == "ACCEPTED":
            try:
                row["percentile"] = application.state.db.get_runtime_percentile(
                    str(row["problem_id"]),
                    int(row.get("max_time_ms") or 0),
                )
            except DatabaseUnavailableError:
                pass
        return row

    @application.get("/api/submissions")
    def recent_submissions(
        limit: int = 30,
        verdict: Optional[str] = None,
        mine: bool = False,
        creds: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    ) -> List[Dict[str, Any]]:
        user_id: Optional[int] = None
        if mine:
            user = get_current_user(creds)
            user_id = int(user["id"])
        clean_verdict = verdict.strip().upper() if verdict and verdict.strip() and verdict.strip().upper() != "ALL" else None
        try:
            return application.state.db.list_recent_submissions(
                limit=min(limit, 100),
                status=clean_verdict,
                user_id=user_id,
            )
        except DatabaseUnavailableError:
            return []

    @application.get("/api/contests")
    def list_contests() -> List[Dict[str, Any]]:
        try:
            return application.state.db.list_contests()
        except DatabaseUnavailableError:
            return []

    @application.post("/api/admin/contests", status_code=status.HTTP_201_CREATED)
    def create_contest(
        body: ContestCreateRequest,
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        _require_admin(user)
        if application.state.db.get_contest(body.id):
            raise HTTPException(status_code=409, detail="이미 존재하는 대회 ID입니다.")
        for pid in body.problem_ids:
            if not application.state.db.get_problem(pid, include_unpublished=False):
                raise HTTPException(status_code=404, detail=f"존재하지 않거나 미공개 문제 ID입니다: {pid}")
        now = datetime.now(timezone.utc)
        contest_doc = {
            "id": body.id,
            "title": body.title,
            "description": body.description,
            "problem_ids": body.problem_ids,
            "starts_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "ends_at": (now + timedelta(minutes=body.duration_minutes)).strftime("%Y-%m-%d %H:%M:%S"),
            "penalty_minutes": body.penalty_minutes,
        }
        application.state.db.create_contest(contest_doc)
        return application.state.db.get_contest(body.id) or contest_doc

    @application.get("/api/contests/{contest_id}/scoreboard")
    def contest_scoreboard(contest_id: str) -> Dict[str, Any]:
        board = application.state.db.get_contest_scoreboard(contest_id)
        if not board:
            raise HTTPException(status_code=404, detail="대회를 찾을 수 없습니다.")
        return board

    @application.get("/api/admin/plagiarism")
    def check_plagiarism(
        problem_id: str = "P1",
        threshold: float = 0.80,
        user: Dict[str, Any] = Depends(get_current_user),
    ) -> Dict[str, Any]:
        _require_admin(user)
        subs = application.state.db.list_accepted_codes_for_problem(problem_id)
        pairs = detect_plagiarism_pairs(subs, threshold=max(0.5, min(1.0, threshold)))
        return {
            "problem_id": problem_id,
            "checked_users": len(subs),
            "threshold_pct": round(threshold * 100.0, 1),
            "flagged_pairs": pairs,
        }

    @application.get("/api/leaderboard")
    def leaderboard(limit: int = 20) -> List[Dict[str, Any]]:
        return application.state.db.get_leaderboard(min(limit, 50))

    @application.get("/")
    def serve_frontend():
        if FRONTEND_HTML.is_file():
            return FileResponse(FRONTEND_HTML, headers={"Cache-Control": "public, max-age=60"})
        raise HTTPException(status_code=404, detail="Not Found")

    return application


app = create_app()

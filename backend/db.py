"""Dual-mode relational DB repository (MySQL on AWS RDS, SQLite in LOCAL_MODE)."""

import os
import queue
import sqlite3
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Iterator, List, Optional

from backend.auth import DEMO_USER, DEMO_USERS, hash_password
from backend.cache import TTLCache
from backend.problems_seed import PROBLEMS_SEED

try:
    import pymysql  # type: ignore
    from pymysql.cursors import DictCursor  # type: ignore
except ImportError:
    pymysql = None
    DictCursor = None


class DatabaseUnavailableError(RuntimeError):
    """Raised when the relational database circuit breaker is open or connection fails."""


class DatabasePoolExhaustedError(DatabaseUnavailableError):
    """Raised when all per-instance DB pool slots are busy."""


PROBLEM_STATUSES = ("VALIDATING", "PUBLISHED", "QUARANTINED")


class Database:
    """Thread-safe repository supporting AWS RDS MySQL and local SQLite with bounded pool & circuit breaker."""

    def __init__(
        self,
        local_mode: bool = False,
        sqlite_path: str = ":memory:",
        mysql_cfg: Optional[Dict[str, Any]] = None,
        max_connections: int = 8,
        pool_acquire_timeout: float = 2.0,
        cb_threshold: int = 3,
        cb_cooldown_sec: float = 10.0,
        cache: Optional[TTLCache] = None,
    ) -> None:
        self.local_mode = local_mode
        self.mysql_cfg = mysql_cfg or {}
        self._lock = threading.Lock()
        self._meta_lock = threading.Lock()
        self._sqlite_conn: Optional[sqlite3.Connection] = None
        self._max_connections = max(1, int(max_connections))
        self._pool_timeout = float(pool_acquire_timeout)
        self._pool_sem = threading.BoundedSemaphore(self._max_connections)
        self._mysql_pool: queue.LifoQueue[Any] = queue.LifoQueue(maxsize=self._max_connections)
        self._active_connections = 0
        self._cb_threshold = max(1, int(cb_threshold))
        self._cb_cooldown_sec = float(cb_cooldown_sec)
        self._cb_failures = 0
        self._cb_open_until = 0.0
        self._forced_outage_until = 0.0
        self.cache = cache or TTLCache()
        if self.local_mode:
            self._sqlite_conn = sqlite3.connect(sqlite_path, check_same_thread=False)
            self._sqlite_conn.row_factory = sqlite3.Row
            self._sqlite_conn.execute("PRAGMA foreign_keys = ON")

    def set_simulated_outage(self, duration_sec: float) -> Dict[str, Any]:
        """Force the DB circuit breaker open (or clear when duration_sec <= 0) for resilience testing/demos."""
        with self._meta_lock:
            if duration_sec > 0:
                self._forced_outage_until = time.monotonic() + min(float(duration_sec), 120.0)
            else:
                self._forced_outage_until = 0.0
                self._cb_failures = 0
                self._cb_open_until = 0.0
        return self.pool_and_circuit_status()

    def pool_and_circuit_status(self) -> Dict[str, Any]:
        now = time.monotonic()
        with self._meta_lock:
            sim_rem = max(0.0, self._forced_outage_until - now)
            cb_rem = max(0.0, self._cb_open_until - now)
            rem = max(sim_rem, cb_rem)
            return {
                "circuit_state": "OPEN" if rem > 0 else "CLOSED",
                "simulated_outage": sim_rem > 0,
                "open_remaining_sec": int(round(rem)),
                "consecutive_failures": self._cb_failures,
                "active_connections": self._active_connections,
                "idle_connections": 1 if self.local_mode else self._mysql_pool.qsize(),
                "max_connections": self._max_connections,
            }

    def _check_circuit(self) -> None:
        now = time.monotonic()
        with self._meta_lock:
            if self._forced_outage_until > now:
                rem = int(round(self._forced_outage_until - now))
                raise DatabaseUnavailableError(f"RDS 서킷 브레이커 OPEN (장애 시뮬레이션 {rem}s 남음)")
            if self._cb_open_until > now:
                rem = int(round(self._cb_open_until - now))
                raise DatabaseUnavailableError(f"RDS 서킷 브레이커 OPEN (재연결 대기 {rem}s)")

    def _record_db_success(self) -> None:
        with self._meta_lock:
            if self._cb_failures or self._cb_open_until:
                self._cb_failures = 0
                self._cb_open_until = 0.0

    def _record_db_failure(self, exc: Exception) -> None:
        # Only open the circuit on connectivity/operational failures, never on duplicate-key/constraint errors.
        err_name = type(exc).__name__
        if "IntegrityError" in err_name or "DataError" in err_name or "ProgrammingError" in err_name:
            return
        with self._meta_lock:
            self._cb_failures += 1
            if self._cb_failures >= self._cb_threshold:
                self._cb_open_until = time.monotonic() + self._cb_cooldown_sec

    def _new_mysql_conn(self) -> Any:
        if pymysql is None:
            raise RuntimeError("pymysql is required when LOCAL_MODE is disabled")
        return pymysql.connect(
            host=self.mysql_cfg["host"],
            user=self.mysql_cfg["user"],
            password=self.mysql_cfg["password"],
            database=self.mysql_cfg["database"],
            port=int(self.mysql_cfg.get("port", 3306)),
            connect_timeout=3,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            cursorclass=DictCursor,
            autocommit=True,
        )

    @contextmanager
    def _cursor(self) -> Iterator[Any]:
        self._check_circuit()
        if not self._pool_sem.acquire(timeout=self._pool_timeout):
            raise DatabasePoolExhaustedError("DB 커넥션 풀 상한에 도달했습니다. 잠시 후 다시 시도해 주세요.")
        with self._meta_lock:
            self._active_connections += 1
        try:
            if self.local_mode:
                assert self._sqlite_conn is not None
                with self._lock:
                    cur = self._sqlite_conn.cursor()
                    try:
                        yield cur
                        self._sqlite_conn.commit()
                        self._record_db_success()
                    except Exception as exc:
                        self._sqlite_conn.rollback()
                        self._record_db_failure(exc)
                        raise
                    finally:
                        cur.close()
                return

            conn = None
            try:
                try:
                    conn = self._mysql_pool.get_nowait()
                    conn.ping(reconnect=True)
                except Exception:
                    if conn is not None:
                        try:
                            conn.close()
                        except Exception:
                            pass
                    conn = self._new_mysql_conn()
            except Exception as exc:
                self._record_db_failure(exc)
                raise DatabaseUnavailableError(f"RDS 연결 실패: {exc}") from exc

            broken = False
            try:
                with conn.cursor() as cur:
                    yield cur
                self._record_db_success()
            except Exception as exc:
                broken = True
                self._record_db_failure(exc)
                raise
            finally:
                if broken:
                    try:
                        conn.close()
                    except Exception:
                        pass
                else:
                    try:
                        self._mysql_pool.put_nowait(conn)
                    except queue.Full:
                        conn.close()
        finally:
            with self._meta_lock:
                self._active_connections = max(0, self._active_connections - 1)
            self._pool_sem.release()

    def _exec(self, cur: Any, sql: str, params: tuple = ()) -> None:
        if self.local_mode:
            cur.execute(sql.replace("%s", "?"), params)
        else:
            cur.execute(sql, params)

    def _fetchall(self, cur: Any, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        self._exec(cur, sql, params)
        rows = cur.fetchall()
        if self.local_mode:
            return [dict(r) for r in rows]
        return list(rows)

    def _fetchone(self, cur: Any, sql: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        self._exec(cur, sql, params)
        row = cur.fetchone()
        if row is None:
            return None
        return dict(row) if self.local_mode else row

    def init_db(self) -> None:
        """Create schema idempotently and seed problems + demo account."""
        pk_col = (
            "id INTEGER PRIMARY KEY AUTOINCREMENT"
            if self.local_mode
            else "id INT AUTO_INCREMENT PRIMARY KEY"
        )
        engine_suffix = "" if self.local_mode else " ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"

        ddl_statements = [
            f"""
            CREATE TABLE IF NOT EXISTS users (
                {pk_col},
                email VARCHAR(255) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                nickname VARCHAR(64) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ){engine_suffix}
            """,
            f"""
            CREATE TABLE IF NOT EXISTS problems (
                id VARCHAR(16) PRIMARY KEY,
                title VARCHAR(128) NOT NULL,
                difficulty VARCHAR(32) NOT NULL,
                description TEXT NOT NULL,
                input_format TEXT NOT NULL,
                output_format TEXT NOT NULL,
                sample_input TEXT NOT NULL,
                sample_output TEXT NOT NULL,
                time_limit_ms INT NOT NULL DEFAULT 3000,
                starter_code TEXT NOT NULL,
                status VARCHAR(24) NOT NULL DEFAULT 'PUBLISHED'
            ){engine_suffix}
            """,
            f"""
            CREATE TABLE IF NOT EXISTS submissions (
                submission_id VARCHAR(64) PRIMARY KEY,
                user_id INT NOT NULL,
                problem_id VARCHAR(16) NOT NULL,
                language VARCHAR(16) NOT NULL DEFAULT 'python',
                status VARCHAR(32) NOT NULL,
                passed_count INT NOT NULL DEFAULT 0,
                total_count INT NOT NULL DEFAULT 0,
                max_time_ms INT NOT NULL DEFAULT 0,
                message TEXT,
                code TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (problem_id) REFERENCES problems(id)
            ){engine_suffix}
            """,
            f"""
            CREATE TABLE IF NOT EXISTS contests (
                id VARCHAR(32) PRIMARY KEY,
                title VARCHAR(128) NOT NULL,
                description TEXT NOT NULL,
                problem_ids VARCHAR(255) NOT NULL,
                starts_at VARCHAR(40) NOT NULL,
                ends_at VARCHAR(40) NOT NULL,
                penalty_minutes INT NOT NULL DEFAULT 20,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ){engine_suffix}
            """,
        ]

        insert_ignore = "INSERT OR IGNORE" if self.local_mode else "INSERT IGNORE"
        with self._cursor() as cur:
            for stmt in ddl_statements:
                cur.execute(stmt)
            # Idempotent migrations for pre-existing databases.
            for alter_sql in (
                "ALTER TABLE submissions ADD COLUMN language VARCHAR(16) NOT NULL DEFAULT 'python'",
                "ALTER TABLE problems ADD COLUMN status VARCHAR(24) NOT NULL DEFAULT 'PUBLISHED'",
            ):
                try:
                    cur.execute(alter_sql)
                except Exception:
                    pass

            for p in PROBLEMS_SEED:
                self._exec(
                    cur,
                    f"""
                    {insert_ignore} INTO problems
                        (id, title, difficulty, description, input_format, output_format,
                         sample_input, sample_output, time_limit_ms, starter_code)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        p["id"],
                        p["title"],
                        p["difficulty"],
                        p["description"],
                        p["input_format"],
                        p["output_format"],
                        p["sample_input"],
                        p["sample_output"],
                        p["time_limit_ms"],
                        p["starter_code"],
                    ),
                )

            for du in DEMO_USERS:
                self._exec(
                    cur,
                    f"{insert_ignore} INTO users (email, password_hash, nickname) VALUES (%s, %s, %s)",
                    (
                        du["email"],
                        hash_password(du["password"]),
                        du["nickname"],
                    ),
                )

            now_utc = datetime.now(timezone.utc)
            self._exec(
                cur,
                f"""
                {insert_ignore} INTO contests
                    (id, title, description, problem_ids, starts_at, ends_at, penalty_minutes)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    "CONTEST-LIVE",
                    "AWS 클라우드 알고리즘 코딩 테스트 (Live)",
                    "4개 문제를 시간 내에 해결하는 실시간 ICPC 방식 코딩 테스트입니다. 오답 제출마다 20분 페널티가 부과됩니다.",
                    "P1,P2,P5,P6",
                    (now_utc - timedelta(seconds=5)).strftime("%Y-%m-%d %H:%M:%S"),
                    (now_utc + timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S"),
                    20,
                ),
            )

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        with self._cursor() as cur:
            return self._fetchone(
                cur,
                "SELECT id, email, password_hash, nickname, created_at FROM users WHERE email = %s",
                (email,),
            )

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        with self._cursor() as cur:
            return self._fetchone(
                cur,
                "SELECT id, email, nickname, created_at FROM users WHERE id = %s",
                (user_id,),
            )

    def create_user(self, email: str, password_hash: str, nickname: str) -> Dict[str, Any]:
        with self._cursor() as cur:
            self._exec(
                cur,
                "INSERT INTO users (email, password_hash, nickname) VALUES (%s, %s, %s)",
                (email, password_hash, nickname),
            )
            return self._fetchone(
                cur,
                "SELECT id, email, nickname, created_at FROM users WHERE email = %s",
                (email,),
            ) or {}

    def list_problems_with_stats(self, include_unpublished: bool = False) -> List[Dict[str, Any]]:
        cache_key = "problems:all" if include_unpublished else "problems:pub"
        cached = self.cache.get_json(cache_key)
        if cached is not None:
            return cached
        where_sql = "" if include_unpublished else "WHERE p.status = 'PUBLISHED'"
        sql = f"""
            SELECT
                p.id,
                p.title,
                p.difficulty,
                p.time_limit_ms,
                p.status,
                COUNT(s.submission_id) AS total_submissions,
                COALESCE(SUM(CASE WHEN s.status = 'ACCEPTED' THEN 1 ELSE 0 END), 0) AS accepted_submissions
            FROM problems p
            LEFT JOIN submissions s ON s.problem_id = p.id
            {where_sql}
            GROUP BY p.id, p.title, p.difficulty, p.time_limit_ms, p.status
            ORDER BY p.id ASC
        """
        try:
            with self._cursor() as cur:
                rows = self._fetchall(cur, sql)
        except DatabaseUnavailableError:
            return [
                {
                    "id": p["id"],
                    "title": p["title"],
                    "difficulty": p["difficulty"],
                    "time_limit_ms": p["time_limit_ms"],
                    "status": "PUBLISHED",
                    "total_submissions": 0,
                    "accepted_submissions": 0,
                    "acceptance_rate": 0.0,
                    "degraded_fallback": True,
                }
                for p in PROBLEMS_SEED
            ]
        for r in rows:
            total = int(r["total_submissions"] or 0)
            acc = int(r["accepted_submissions"] or 0)
            r["total_submissions"] = total
            r["accepted_submissions"] = acc
            r["acceptance_rate"] = round((acc / total) * 100, 1) if total > 0 else 0.0
            r["status"] = str(r.get("status") or "PUBLISHED")
        self.cache.set_json(cache_key, rows, ttl_sec=8.0)
        return rows

    def get_problem(self, problem_id: str, include_unpublished: bool = False) -> Optional[Dict[str, Any]]:
        cache_key = f"problem:{problem_id}:{'all' if include_unpublished else 'pub'}"
        cached = self.cache.get_json(cache_key)
        if cached is not None:
            return cached
        try:
            with self._cursor() as cur:
                row = self._fetchone(cur, "SELECT * FROM problems WHERE id = %s", (problem_id,))
        except DatabaseUnavailableError:
            for p in PROBLEMS_SEED:
                if p["id"] == problem_id:
                    return {**p, "status": "PUBLISHED", "degraded_fallback": True}
            return None
        if not row:
            return None
        row["status"] = str(row.get("status") or "PUBLISHED")
        if not include_unpublished and row["status"] != "PUBLISHED":
            return None
        self.cache.set_json(cache_key, row, ttl_sec=15.0)
        return row

    def create_problem(self, p: Dict[str, Any], status: str = "PUBLISHED") -> None:
        prob_status = status if status in PROBLEM_STATUSES else "PUBLISHED"
        cols = (
            "id", "title", "difficulty", "description", "input_format", "output_format",
            "sample_input", "sample_output", "time_limit_ms", "starter_code", "status",
        )
        row_vals = tuple(p[c] for c in cols[:-1]) + (prob_status,)
        with self._cursor() as cur:
            self._exec(
                cur,
                f"INSERT INTO problems ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))})",
                row_vals,
            )
        self.cache.invalidate_prefix("problem")

    def update_problem_status(self, problem_id: str, status: str) -> None:
        if status not in PROBLEM_STATUSES:
            raise ValueError(f"Invalid problem status: {status}")
        with self._cursor() as cur:
            self._exec(cur, "UPDATE problems SET status = %s WHERE id = %s", (status, problem_id))
        self.cache.invalidate_prefix("problem")

    def insert_submission(
        self,
        submission_id: str,
        user_id: int,
        problem_id: str,
        status: str,
        passed_count: int,
        total_count: int,
        max_time_ms: int,
        message: str,
        code: str,
        language: str = "python",
    ) -> None:
        with self._cursor() as cur:
            if self.local_mode:
                sql = """
                    INSERT INTO submissions
                        (submission_id, user_id, problem_id, language, status, passed_count, total_count, max_time_ms, message, code)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT(submission_id) DO UPDATE SET
                        status = excluded.status,
                        passed_count = excluded.passed_count,
                        total_count = excluded.total_count,
                        max_time_ms = excluded.max_time_ms,
                        message = excluded.message
                """
            else:
                sql = """
                    INSERT INTO submissions
                        (submission_id, user_id, problem_id, language, status, passed_count, total_count, max_time_ms, message, code)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        status = VALUES(status),
                        passed_count = VALUES(passed_count),
                        total_count = VALUES(total_count),
                        max_time_ms = VALUES(max_time_ms),
                        message = VALUES(message)
                """
            self._exec(
                cur,
                sql,
                (
                    submission_id,
                    user_id,
                    problem_id,
                    language,
                    status,
                    passed_count,
                    total_count,
                    max_time_ms,
                    message,
                    code,
                ),
            )
        self.cache.invalidate_prefix("problems:")
        self.cache.invalidate_prefix("leaderboard:")
        self.cache.invalidate_prefix("scoreboard:")

    def get_submission(self, submission_id: str) -> Optional[Dict[str, Any]]:
        sql = """
            SELECT submission_id, user_id, problem_id, language, status, passed_count,
                   total_count, max_time_ms, message, code, created_at
            FROM submissions
            WHERE submission_id = %s
        """
        with self._cursor() as cur:
            row = self._fetchone(cur, sql, (submission_id,))
        if row and row.get("created_at") is not None:
            row["created_at"] = str(row["created_at"])
        return row

    def list_recent_submissions(
        self,
        limit: int = 30,
        status: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        clauses: List[str] = []
        params: List[Any] = []
        if status:
            clauses.append("s.status = %s")
            params.append(status)
        if user_id is not None:
            clauses.append("s.user_id = %s")
            params.append(int(user_id))
        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(int(limit))
        sql = f"""
            SELECT
                s.submission_id,
                s.problem_id,
                s.language,
                p.title AS problem_title,
                u.nickname,
                s.status,
                s.passed_count,
                s.total_count,
                s.max_time_ms,
                s.message,
                s.created_at
            FROM submissions s
            JOIN users u ON u.id = s.user_id
            JOIN problems p ON p.id = s.problem_id
            {where_sql}
            ORDER BY s.created_at DESC, s.submission_id DESC
            LIMIT %s
        """
        with self._cursor() as cur:
            rows = self._fetchall(cur, sql, tuple(params))
        for r in rows:
            if r.get("created_at") is not None:
                r["created_at"] = str(r["created_at"])
        return rows

    def get_system_stats(self) -> Dict[str, Any]:
        """Aggregate live submission/verdict metrics from RDS/SQLite for KPI and status views."""
        sql = """
            SELECT
                COUNT(*) AS total_submissions,
                COALESCE(SUM(CASE WHEN status = 'ACCEPTED' THEN 1 ELSE 0 END), 0) AS accepted_submissions,
                COALESCE(SUM(CASE WHEN status = 'SECURITY_BLOCKED' THEN 1 ELSE 0 END), 0) AS security_blocked,
                COALESCE(SUM(CASE WHEN status = 'TIME_LIMIT_EXCEEDED' THEN 1 ELSE 0 END), 0) AS timeout_count
            FROM submissions
        """
        with self._cursor() as cur:
            row = self._fetchone(cur, sql) or {}
            users_row = self._fetchone(cur, "SELECT COUNT(*) AS cnt FROM users") or {}
            probs_row = self._fetchone(cur, "SELECT COUNT(*) AS cnt FROM problems") or {}
        total = int(row.get("total_submissions") or 0)
        acc = int(row.get("accepted_submissions") or 0)
        return {
            "total_submissions": total,
            "accepted_submissions": acc,
            "acceptance_rate": round((acc / total) * 100, 1) if total > 0 else 0.0,
            "security_blocked": int(row.get("security_blocked") or 0),
            "timeout_count": int(row.get("timeout_count") or 0),
            "total_users": int(users_row.get("cnt") or 0),
            "total_problems": int(probs_row.get("cnt") or 0),
        }

    def get_leaderboard(self, limit: int = 20) -> List[Dict[str, Any]]:
        cache_key = f"leaderboard:{int(limit)}"
        cached = self.cache.get_json(cache_key)
        if cached is not None:
            return cached
        sql = """
            SELECT
                u.nickname,
                COUNT(DISTINCT CASE WHEN s.status = 'ACCEPTED' THEN s.problem_id END) AS solved_count,
                COALESCE(SUM(CASE WHEN s.status = 'ACCEPTED' THEN 1 ELSE 0 END), 0) AS accepted_submissions,
                COUNT(s.submission_id) AS total_submissions,
                ROUND(AVG(CASE WHEN s.status = 'ACCEPTED' THEN s.max_time_ms END), 1) AS avg_time_ms
            FROM users u
            JOIN submissions s ON s.user_id = u.id
            GROUP BY u.id, u.nickname
            ORDER BY solved_count DESC, avg_time_ms ASC, total_submissions ASC
            LIMIT %s
        """
        try:
            with self._cursor() as cur:
                rows = self._fetchall(cur, sql, (int(limit),))
        except DatabaseUnavailableError:
            return []
        for r in rows:
            r["solved_count"] = int(r["solved_count"] or 0)
            r["accepted_submissions"] = int(r["accepted_submissions"] or 0)
            r["total_submissions"] = int(r["total_submissions"] or 0)
            r["avg_time_ms"] = float(r["avg_time_ms"]) if r["avg_time_ms"] is not None else None
        self.cache.set_json(cache_key, rows, ttl_sec=5.0)
        return rows

    def get_user_problem_states(self, user_id: int) -> Dict[str, str]:
        """Return {problem_id: 'SOLVED' | 'ATTEMPTED'} for a user."""
        sql = """
            SELECT problem_id,
                   MAX(CASE WHEN status = 'ACCEPTED' THEN 1 ELSE 0 END) AS solved
            FROM submissions
            WHERE user_id = %s
            GROUP BY problem_id
        """
        with self._cursor() as cur:
            rows = self._fetchall(cur, sql, (int(user_id),))
        return {str(r["problem_id"]): ("SOLVED" if int(r["solved"] or 0) else "ATTEMPTED") for r in rows}

    def get_runtime_percentile(self, problem_id: str, max_time_ms: int) -> Dict[str, Any]:
        """Compute what percentage of ACCEPTED submissions for this problem are slower/equal."""
        sql = """
            SELECT
                COUNT(*) AS sample_size,
                COALESCE(SUM(CASE WHEN max_time_ms >= %s THEN 1 ELSE 0 END), 0) AS slower_or_equal,
                ROUND(AVG(max_time_ms), 1) AS avg_time_ms
            FROM submissions
            WHERE problem_id = %s AND status = 'ACCEPTED'
        """
        with self._cursor() as cur:
            row = self._fetchone(cur, sql, (int(max_time_ms), problem_id)) or {}
        n = int(row.get("sample_size") or 0)
        slower = int(row.get("slower_or_equal") or 0)
        return {
            "sample_size": n,
            "faster_than_pct": round((slower / n) * 100.0, 1) if n > 0 else 100.0,
            "avg_time_ms": float(row["avg_time_ms"]) if row.get("avg_time_ms") is not None else float(max_time_ms),
        }

    def list_contests(self) -> List[Dict[str, Any]]:
        with self._cursor() as cur:
            rows = self._fetchall(cur, "SELECT * FROM contests ORDER BY created_at DESC, id ASC")
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        out: List[Dict[str, Any]] = []
        for r in rows:
            pids = [p.strip() for p in str(r["problem_ids"]).split(",") if p.strip()]
            starts = str(r["starts_at"])
            ends = str(r["ends_at"])
            state = "UPCOMING" if now_str < starts else ("ENDED" if now_str > ends else "LIVE")
            out.append({
                "id": r["id"],
                "title": r["title"],
                "description": r["description"],
                "problem_ids": pids,
                "starts_at": starts,
                "ends_at": ends,
                "penalty_minutes": int(r["penalty_minutes"]),
                "state": state,
            })
        return out

    def get_contest(self, contest_id: str) -> Optional[Dict[str, Any]]:
        for c in self.list_contests():
            if c["id"] == contest_id:
                return c
        return None

    def create_contest(self, contest: Dict[str, Any]) -> None:
        with self._cursor() as cur:
            self._exec(
                cur,
                """
                INSERT INTO contests (id, title, description, problem_ids, starts_at, ends_at, penalty_minutes)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    contest["id"],
                    contest["title"],
                    contest["description"],
                    ",".join(contest["problem_ids"]),
                    contest["starts_at"],
                    contest["ends_at"],
                    int(contest["penalty_minutes"]),
                ),
            )
        self.cache.invalidate_prefix("scoreboard:")

    def get_contest_scoreboard(self, contest_id: str) -> Optional[Dict[str, Any]]:
        cache_key = f"scoreboard:{contest_id}"
        cached = self.cache.get_json(cache_key)
        if cached is not None:
            return cached
        try:
            contest = self.get_contest(contest_id)
        except DatabaseUnavailableError:
            return None
        if not contest:
            return None
        pids: List[str] = contest["problem_ids"]
        if not pids:
            return {"contest": contest, "rows": []}
        placeholders = ", ".join(["%s"] * len(pids))
        sql = f"""
            SELECT s.user_id, u.nickname, s.problem_id, s.status, s.created_at
            FROM submissions s
            JOIN users u ON u.id = s.user_id
            WHERE s.problem_id IN ({placeholders})
              AND s.created_at >= %s
              AND s.created_at <= %s
            ORDER BY s.created_at ASC, CASE WHEN s.status = 'ACCEPTED' THEN 1 ELSE 0 END ASC, s.submission_id ASC
        """
        try:
            with self._cursor() as cur:
                subs = self._fetchall(cur, sql, tuple(pids) + (contest["starts_at"], contest["ends_at"]))
        except DatabaseUnavailableError:
            return {"contest": contest, "rows": [], "degraded_fallback": True}

        start_dt = datetime.strptime(contest["starts_at"][:19], "%Y-%m-%d %H:%M:%S")
        penalty_unit = int(contest["penalty_minutes"])
        board: Dict[int, Dict[str, Any]] = {}

        for row in subs:
            uid = int(row["user_id"])
            entry = board.setdefault(
                uid,
                {
                    "user_id": uid,
                    "nickname": row["nickname"],
                    "solved_count": 0,
                    "total_penalty_min": 0,
                    "problems": {pid: {"status": "NONE", "attempts": 0, "time_min": None} for pid in pids},
                },
            )
            cell = entry["problems"][row["problem_id"]]
            if cell["status"] == "AC":
                continue  # Ignore submissions after first AC per ICPC rules.
            cell["attempts"] += 1
            if row["status"] == "ACCEPTED":
                try:
                    sub_dt = datetime.strptime(str(row["created_at"])[:19], "%Y-%m-%d %H:%M:%S")
                    elapsed_min = max(0, int((sub_dt - start_dt).total_seconds() // 60))
                except ValueError:
                    elapsed_min = 0
                cell["status"] = "AC"
                cell["time_min"] = elapsed_min
                entry["solved_count"] += 1
                entry["total_penalty_min"] += elapsed_min + (cell["attempts"] - 1) * penalty_unit
            else:
                cell["status"] = "WA"

        ranked = sorted(
            board.values(),
            key=lambda r: (-r["solved_count"], r["total_penalty_min"], r["nickname"]),
        )
        for idx, r in enumerate(ranked, start=1):
            r["rank"] = idx
        result = {"contest": contest, "rows": ranked}
        self.cache.set_json(cache_key, result, ttl_sec=5.0)
        return result

    def list_accepted_codes_for_problem(self, problem_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Return latest ACCEPTED code per user for plagiarism similarity checks."""
        sql = """
            SELECT s.submission_id, s.user_id, u.nickname, s.language, s.code, s.created_at
            FROM submissions s
            JOIN users u ON u.id = s.user_id
            WHERE s.problem_id = %s AND s.status = 'ACCEPTED'
            ORDER BY s.created_at DESC, s.submission_id DESC
            LIMIT %s
        """
        with self._cursor() as cur:
            rows = self._fetchall(cur, sql, (problem_id, int(limit)))
        latest_by_user: Dict[int, Dict[str, Any]] = {}
        for r in rows:
            uid = int(r["user_id"])
            if uid not in latest_by_user:
                r["created_at"] = str(r.get("created_at") or "")
                latest_by_user[uid] = r
        return list(latest_by_user.values())

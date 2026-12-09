from __future__ import annotations

import importlib

from fastapi.testclient import TestClient


def _make_client(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCAL_MODE", "1")
    monkeypatch.setenv("LOCAL_SYNC_JUDGE", "1")
    monkeypatch.setenv("LOCAL_DB_PATH", str(tmp_path / "judge_test.db"))
    monkeypatch.setenv("JWT_SECRET", "test-secret-key-for-pytest-123456")

    import backend.app as app_mod
    import backend.db as db_mod
    import backend.store as store_mod

    importlib.reload(db_mod)
    importlib.reload(store_mod)
    importlib.reload(app_mod)
    return TestClient(app_mod.app)


def test_health_whoami_and_frontend(tmp_path, monkeypatch):
    with _make_client(tmp_path, monkeypatch) as client:
        assert client.get("/").status_code == 200
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["mode"] == "local"

        whoami = client.get("/api/whoami")
        assert whoami.status_code == 200
        body = whoami.json()
        assert "instance_id" in body and "az" in body

        probs = client.get("/api/problems")
        assert probs.status_code == 200
        assert len(probs.json()) == 8

        p1 = client.get("/api/problems/P1")
        assert p1.status_code == 200
        assert len(p1.json()["presets"]) == 7

        deep_health = client.get("/api/health?deep=1")
        assert deep_health.status_code == 200
        assert deep_health.json()["db"]["connected"] is True

        sys_st = client.get("/api/system/status")
        assert sys_st.status_code == 200
        sys_body = sys_st.json()
        assert sys_body["rds"]["connected"] is True
        assert sys_body["sandbox"]["allowed_modules_count"] == 20
        assert sys_body["sandbox"]["max_output_kb"] == 64


def test_auth_and_submission_lifecycle(tmp_path, monkeypatch):
    with _make_client(tmp_path, monkeypatch) as client:
        # Unauthenticated submit must be rejected.
        unauth = client.post("/api/submit", json={"problem_id": "P1", "code": "print(1)"})
        assert unauth.status_code == 401

        # Register, duplicate check, login, and demo login.
        reg = client.post(
            "/api/auth/register",
            json={"email": "student@yc.ac.kr", "password": "password123", "nickname": "student1"},
        )
        assert reg.status_code == 201
        token = reg.json()["token"]

        dup = client.post(
            "/api/auth/register",
            json={"email": "student@yc.ac.kr", "password": "password123", "nickname": "student1"},
        )
        assert dup.status_code == 409

        bad_login = client.post(
            "/api/auth/login",
            json={"email": "student@yc.ac.kr", "password": "wrong"},
        )
        assert bad_login.status_code == 401

        demo = client.post("/api/auth/demo")
        assert demo.status_code == 200
        assert demo.json()["user"]["nickname"] == "aws_student"

        headers = {"Authorization": f"Bearer {token}"}

        # Submit AC solution for P1.
        sub_ac = client.post(
            "/api/submit",
            headers=headers,
            json={"problem_id": "P1", "code": "a, b = map(int, input().split())\nprint(a + b)\n"},
        )
        assert sub_ac.status_code == 202
        ac_id = sub_ac.json()["submission_id"]

        # Unauthenticated & cross-user status reads must be rejected (401 / 403).
        assert client.get(f"/api/status/{ac_id}").status_code == 401
        demo_headers = {"Authorization": f"Bearer {demo.json()['token']}"}
        assert client.get(f"/api/status/{ac_id}", headers=demo_headers).status_code == 403

        st_ac = client.get(f"/api/status/{ac_id}", headers=headers).json()
        assert st_ac["status"] == "ACCEPTED"
        assert st_ac["passed_count"] == 4

        # Submit WA solution for P1.
        sub_wa = client.post(
            "/api/submit",
            headers=headers,
            json={"problem_id": "P1", "code": "print(0)\n"},
        )
        st_wa = client.get(f"/api/status/{sub_wa.json()['submission_id']}", headers=headers).json()
        assert st_wa["status"] == "WRONG_ANSWER"

        # Submit malicious code.
        sub_sec = client.post(
            "/api/submit",
            headers=headers,
            json={"problem_id": "P1", "code": "import os\nos.system('whoami')\n"},
        )
        st_sec = client.get(f"/api/status/{sub_sec.json()['submission_id']}", headers=headers).json()
        assert st_sec["status"] == "SECURITY_BLOCKED"

        # Verify RDS history, verdict/mine filtering, & leaderboard aggregations.
        history = client.get("/api/submissions").json()
        assert len(history) == 3
        sec_only = client.get("/api/submissions?verdict=SECURITY_BLOCKED").json()
        assert len(sec_only) == 1 and sec_only[0]["status"] == "SECURITY_BLOCKED"
        mine_only = client.get("/api/submissions?mine=1", headers=headers).json()
        assert len(mine_only) == 3
        assert client.get("/api/submissions?mine=1").status_code == 401
        board = client.get("/api/leaderboard").json()
        assert board[0]["nickname"] == "student1"
        assert board[0]["solved_count"] == 1
        assert board[0]["total_submissions"] == 3


def test_demo_stress_and_disable_toggle(tmp_path, monkeypatch):
    monkeypatch.setenv("ENABLE_DEMO_TOOLS", "1")
    with _make_client(tmp_path, monkeypatch) as client:
        demo_token = client.post("/api/auth/demo").json()["token"]
        headers = {"Authorization": f"Bearer {demo_token}"}

        assert client.post("/api/demo/stress", json={"duration_sec": 5, "workers": 1}).status_code == 401
        started = client.post("/api/demo/stress", headers=headers, json={"duration_sec": 5, "workers": 1})
        assert started.status_code == 200
        assert started.json()["active"] is True

        stopped = client.delete("/api/demo/stress", headers=headers)
        assert stopped.status_code == 200
        assert stopped.json()["active"] is False

    monkeypatch.setenv("ENABLE_DEMO_TOOLS", "0")
    with _make_client(tmp_path, monkeypatch) as client:
        demo_token = client.post("/api/auth/demo").json()["token"]
        headers = {"Authorization": f"Bearer {demo_token}"}
        assert client.post("/api/demo/stress", headers=headers, json={"duration_sec": 5, "workers": 1}).status_code == 403


def test_validation_rate_limit_and_demo_toggle(tmp_path, monkeypatch):
    monkeypatch.setenv("SUBMIT_RATE_LIMIT_PER_MIN", "2")
    monkeypatch.setenv("ENABLE_DEMO_LOGIN", "0")
    with _make_client(tmp_path, monkeypatch) as client:
        assert client.post("/api/auth/demo").status_code == 403

        # Weak password & malformed email rejected.
        assert client.post(
            "/api/auth/register",
            json={"email": "not-an-email", "password": "password123", "nickname": "u1"},
        ).status_code == 422
        assert client.post(
            "/api/auth/register",
            json={"email": "u1@example.com", "password": "short", "nickname": "u1"},
        ).status_code == 422

        token = client.post(
            "/api/auth/register",
            json={"email": "u1@example.com", "password": "password123", "nickname": "u1"},
        ).json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        assert client.post("/api/submit", headers=headers, json={"problem_id": "P1", "code": "print(1)"}).status_code == 202
        assert client.post("/api/submit", headers=headers, json={"problem_id": "P1", "code": "print(2)"}).status_code == 202
        assert client.post("/api/submit", headers=headers, json={"problem_id": "P1", "code": "print(3)"}).status_code == 429


def test_admin_problem_upload_validates_reference_solution(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCAL_TESTCASES_DIR", str(tmp_path / "tc"))
    with _make_client(tmp_path, monkeypatch) as client:
        admin = {"Authorization": f"Bearer {client.post('/api/auth/demo').json()['token']}"}
        body = {
            "id": "P9",
            "title": "두 배",
            "description": "정수 N을 입력받아 2N을 출력하세요.",
            "testcases": [{"input": "3\n", "output": "6\n"}, {"input": "-4\n", "output": "-8\n"}],
            "reference_code": "print(int(input()) * 2)\n",
        }

        user_token = client.post(
            "/api/auth/register",
            json={"email": "u9@example.com", "password": "password123", "nickname": "u9"},
        ).json()["token"]
        assert client.post("/api/admin/problems", headers={"Authorization": f"Bearer {user_token}"}, json=body).status_code == 403
        assert client.post("/api/admin/problems", headers=admin, json={**body, "id": "../X"}).status_code == 422

        res = client.post("/api/admin/problems", headers=admin, json=body)
        assert res.status_code == 201
        assert (tmp_path / "tc" / "P9" / "2.out").read_text() == "-8\n"
        verdict = client.get(f"/api/status/{res.json()['validation_submission_id']}", headers=admin).json()
        assert verdict["status"] == "ACCEPTED" and verdict["total_count"] == 2
        assert client.get("/api/problems/P9").status_code == 200
        assert client.post("/api/admin/problems", headers=admin, json=body).status_code == 409


def test_javascript_submission_and_language_validation(tmp_path, monkeypatch):
    with _make_client(tmp_path, monkeypatch) as client:
        token = client.post("/api/auth/demo").json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        p1 = client.get("/api/problems/P1").json()
        assert "javascript" in p1["presets_by_language"]
        assert p1["starter_code_js"]

        # Unsupported language rejected with 422.
        assert client.post(
            "/api/submit",
            headers=headers,
            json={"problem_id": "P1", "code": "int main(){}", "language": "cpp"},
        ).status_code == 422

        # JavaScript AC submission runs end-to-end and records language in history.
        sub = client.post(
            "/api/submit",
            headers=headers,
            json={"problem_id": "P1", "code": p1["starter_code_js"], "language": "javascript"},
        )
        assert sub.status_code == 202
        sub_id = sub.json()["submission_id"]
        verdict = client.get(f"/api/status/{sub_id}", headers=headers).json()
        assert verdict["status"] == "ACCEPTED"
        assert verdict["language"] == "javascript"
        assert verdict["passed_count"] == 4

        history = client.get("/api/submissions", headers=headers).json()
        assert any(row["submission_id"] == sub_id and row["language"] == "javascript" for row in history)


def test_custom_run_code_view_solved_badges_and_percentile(tmp_path, monkeypatch):
    with _make_client(tmp_path, monkeypatch) as client:
        demo = {"Authorization": f"Bearer {client.post('/api/auth/demo').json()['token']}"}
        other = {
            "Authorization": f"Bearer {client.post('/api/auth/register', json={'email': 'other@ex.com', 'password': 'password123', 'nickname': 'other'}).json()['token']}"
        }

        # Custom Run (Python & JS) executes without persisting and preserves >120-char output (up to 4KB).
        run_py = client.post("/api/run", headers=demo, json={"code": "a,b=map(int,input().split())\nprint(a*b)", "language": "python", "custom_input": "6 7\n"})
        assert run_py.status_code == 200 and run_py.json()["status"] == "OK" and run_py.json()["stdout"] == "42"
        run_long = client.post("/api/run", headers=demo, json={"code": "print('X' * 300)", "language": "python", "custom_input": ""})
        assert run_long.status_code == 200 and len(run_long.json()["stdout"]) == 300
        run_js = client.post("/api/run", headers=demo, json={"code": "const [a,b]=readInput().trim().split(/\\s+/).map(Number);console.log(a*b);", "language": "javascript", "custom_input": "6 7\n"})
        assert run_js.status_code == 200 and run_js.json()["status"] == "OK" and run_js.json()["stdout"] == "42"
        run_sec = client.post("/api/run", headers=demo, json={"code": "import os\nos.system('id')", "language": "python", "custom_input": ""})
        assert run_sec.status_code == 200 and run_sec.json()["status"] == "SECURITY_BLOCKED"
        assert client.get("/api/submissions").json() == []

        # Submit AC -> solved badge + percentile + code detail (403 for other non-admin).
        sub_id = client.post("/api/submit", headers=other, json={"problem_id": "P1", "code": "a,b=map(int,input().split())\nprint(a+b)\n"}).json()["submission_id"]
        st = client.get(f"/api/status/{sub_id}", headers=other).json()
        assert st["status"] == "ACCEPTED" and "percentile" in st
        probs = {p["id"]: p for p in client.get("/api/problems", headers=other).json()}
        assert probs["P1"]["user_state"] == "SOLVED" and probs["P2"]["user_state"] is None

        detail = client.get(f"/api/submissions/{sub_id}", headers=other).json()
        assert "print(a+b)" in detail["code"]
        third = {
            "Authorization": f"Bearer {client.post('/api/auth/register', json={'email': 'third@ex.com', 'password': 'password123', 'nickname': 'third'}).json()['token']}"
        }
        assert client.get(f"/api/submissions/{sub_id}", headers=third).status_code == 403


def test_live_contest_icpc_scoreboard_and_creation(tmp_path, monkeypatch):
    with _make_client(tmp_path, monkeypatch) as client:
        admin = {"Authorization": f"Bearer {client.post('/api/auth/demo').json()['token']}"}
        contests = client.get("/api/contests").json()
        assert any(c["id"] == "CONTEST-LIVE" and c["state"] == "LIVE" for c in contests)

        # 1 WA + 1 AC on P1 -> ICPC penalty includes 20-min wrong-attempt penalty.
        client.post("/api/submit", headers=admin, json={"problem_id": "P1", "code": "print(999)\n"})
        client.post("/api/submit", headers=admin, json={"problem_id": "P1", "code": "a,b=map(int,input().split())\nprint(a+b)\n"})
        board = client.get("/api/contests/CONTEST-LIVE/scoreboard").json()
        assert len(board["rows"]) == 1
        row = board["rows"][0]
        assert row["solved_count"] == 1
        assert row["problems"]["P1"]["status"] == "AC"
        assert row["problems"]["P1"]["attempts"] == 2
        assert row["total_penalty_min"] >= 20

        # Admin creates custom contest; duplicate returns 409.
        c_body = {"id": "FINAL-2026", "title": "기말 모의고사", "problem_ids": ["P5", "P8"], "duration_minutes": 60}
        assert client.post("/api/admin/contests", headers=admin, json=c_body).status_code == 201
        assert client.post("/api/admin/contests", headers=admin, json=c_body).status_code == 409


def test_plagiarism_detection_and_soar_three_strike_cooldown(tmp_path, monkeypatch):
    with _make_client(tmp_path, monkeypatch) as client:
        admin = {"Authorization": f"Bearer {client.post('/api/auth/demo').json()['token']}"}
        u1_reg = client.post('/api/auth/register', json={'email': 's1@ex.com', 'password': 'password123', 'nickname': 'alice'}).json()
        u1 = {"Authorization": f"Bearer {u1_reg['token']}"}
        u1_id = u1_reg["user"]["id"]
        u2 = {"Authorization": f"Bearer {client.post('/api/auth/register', json={'email': 's2@ex.com', 'password': 'password123', 'nickname': 'bob'}).json()['token']}"}

        # Structurally identical code with renamed variables must be flagged.
        code_a = "a, b = map(int, input().split())\nans = a + b\nprint(ans)\n"
        code_b = "# copied and renamed\nx, y = map(int, input().split())\ntotal = x + y\nprint(total)\n"
        client.post("/api/submit", headers=u1, json={"problem_id": "P1", "code": code_a})
        client.post("/api/submit", headers=u2, json={"problem_id": "P1", "code": code_b})

        plag = client.get("/api/admin/plagiarism?problem_id=P1&threshold=0.8", headers=admin).json()
        assert plag["checked_users"] == 2
        assert len(plag["flagged_pairs"]) == 1
        assert plag["flagged_pairs"][0]["similarity_pct"] == 100.0
        assert client.get("/api/admin/plagiarism?problem_id=P1", headers=u1).status_code == 403

        # 3 SECURITY_BLOCKED submissions trigger 60s SOAR cooldown -> 4th submit returns 403.
        for _ in range(3):
            res = client.post("/api/submit", headers=u1, json={"problem_id": "P1", "code": "import os\nos.system('id')"})
            assert res.status_code == 202
        blocked = client.post("/api/submit", headers=u1, json={"problem_id": "P1", "code": "print(1)"})
        assert blocked.status_code == 403
        assert "SOAR" in blocked.json()["detail"]

        # Admin limit reset clears SOAR cooldown immediately; non-admin is rejected.
        assert client.post("/api/admin/limits/reset", headers=u1).status_code == 403
        reset = client.post("/api/admin/limits/reset", headers=admin, json={"user_id": u1_id})
        assert reset.status_code == 200 and reset.json()["reset"] is True
        assert client.post("/api/submit", headers=u1, json={"problem_id": "P1", "code": "print(1)"}).status_code == 202


def test_degraded_mode_stateless_jwt_and_rds_deferred_replay(tmp_path, monkeypatch):
    with _make_client(tmp_path, monkeypatch) as client:
        admin = {"Authorization": f"Bearer {client.post('/api/auth/demo').json()['token']}"}
        contestant = {
            "Authorization": f"Bearer {client.post('/api/auth/register', json={'email': 'deg@ex.com', 'password': 'password123', 'nickname': 'resilient'}).json()['token']}"
        }

        # Open RDS circuit breaker (simulating RDS reboot / connection saturation).
        outage = client.post("/api/admin/chaos/rds-outage", headers=admin, json={"duration_sec": 30})
        assert outage.status_code == 200
        assert outage.json()["pool"]["circuit_state"] == "OPEN"

        sys_st = client.get("/api/system/status").json()
        assert sys_st["degraded_mode"] is True
        assert sys_st["rds"]["connected"] is False

        # Contestant can still browse seed problems, run Test Runs, and enqueue & judge Submissions!
        probs = client.get("/api/problems", headers=contestant)
        assert probs.status_code == 200 and len(probs.json()) == 8
        assert probs.json()[0]["degraded_fallback"] is True
        assert client.get("/api/problems/P1").status_code == 200

        run_res = client.post("/api/run", headers=contestant, json={"code": "print(99)", "language": "python", "custom_input": ""})
        assert run_res.status_code == 200 and run_res.json()["stdout"] == "99"

        sub = client.post(
            "/api/submit",
            headers=contestant,
            json={"problem_id": "P1", "code": "a, b = map(int, input().split())\nprint(a + b)\n"},
        )
        assert sub.status_code == 202
        sid = sub.json()["submission_id"]
        verdict = client.get(f"/api/status/{sid}", headers=contestant).json()
        assert verdict["status"] == "ACCEPTED"
        assert verdict["rds_synced"] is False

        # Close RDS circuit breaker -> deferred submission automatically replays into RDS history & leaderboard.
        healed = client.post("/api/admin/chaos/rds-outage", headers=admin, json={"duration_sec": 0})
        assert healed.status_code == 200
        assert healed.json()["pool"]["circuit_state"] == "CLOSED"
        assert healed.json()["replayed_submissions"] == 1

        history = client.get("/api/submissions", headers=contestant).json()
        assert any(r["submission_id"] == sid and r["status"] == "ACCEPTED" for r in history)


def test_dlq_poison_redrive_and_problem_verification_quarantine(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCAL_TESTCASES_DIR", str(tmp_path / "tc"))
    with _make_client(tmp_path, monkeypatch) as client:
        admin = {"Authorization": f"Bearer {client.post('/api/auth/demo').json()['token']}"}

        # 1) Inject poison-pill job -> quarantined in DLQ with SYSTEM_ERROR -> 1-click Redrive recovers to ACCEPTED.
        poison = client.post("/api/admin/chaos/dlq-poison", headers=admin, json={"problem_id": "P1", "language": "python"})
        assert poison.status_code == 202
        psid = poison.json()["submission_id"]
        failed = client.get(f"/api/status/{psid}", headers=admin).json()
        assert failed["status"] == "SYSTEM_ERROR" and failed["dlq_quarantined"] is True
        assert client.get("/api/system/status").json()["sqs"]["queues"]["dlq"]["visible"] == 1

        redriven = client.post("/api/admin/dlq/redrive", headers=admin).json()
        assert redriven["redriven"] == 1 and psid in redriven["submission_ids"]
        recovered = client.get(f"/api/status/{psid}", headers=admin).json()
        assert recovered["status"] == "ACCEPTED"
        assert client.get("/api/system/status").json()["sqs"]["queues"]["dlq"]["visible"] == 0

        # 2) Broken reference solution quarantines problem (hidden from contestants, zero pollution in submissions).
        subs_before = len(client.get("/api/submissions").json())
        bad_prob = {
            "id": "PBAD",
            "title": "잘못된 출제",
            "description": "레퍼런스 오답 검증 테스트",
            "testcases": [{"input": "5\n", "output": "10\n"}],
            "reference_code": "print(999)\n",
        }
        up = client.post("/api/admin/problems", headers=admin, json=bad_prob)
        assert up.status_code == 201
        assert up.json()["problem_status"] == "QUARANTINED"
        assert client.get("/api/problems/PBAD").status_code == 404
        assert client.post("/api/submit", headers=admin, json={"problem_id": "PBAD", "code": "print(10)\n"}).status_code == 404
        admin_probs = client.get("/api/admin/problems", headers=admin).json()
        assert any(p["id"] == "PBAD" and p["status"] == "QUARANTINED" for p in admin_probs)
        assert len(client.get("/api/submissions").json()) == subs_before


def test_bounded_db_pool_and_ttl_cache(tmp_path, monkeypatch):
    from backend.cache import TTLCache

    cache = TTLCache(max_items=64)
    assert cache.get_json("k1") is None
    cache.set_json("k1", {"ok": True}, ttl_sec=10)
    assert cache.get_json("k1") == {"ok": True}
    snap = cache.snapshot()
    assert snap["mode"] == "memory" and snap["hits"] == 1 and snap["misses"] == 1

    # Exhausting DB_POOL_MAX=1 returns clean 503 Retry-After instead of crashing.
    monkeypatch.setenv("DB_POOL_MAX", "1")
    with _make_client(tmp_path, monkeypatch) as client:
        db = client.app.state.db
        db._pool_timeout = 0.05
        assert db._pool_sem.acquire(blocking=False) is True
        try:
            resp = client.post(
                "/api/auth/register",
                json={"email": "pool@ex.com", "password": "password123", "nickname": "pooler"},
            )
            assert resp.status_code == 503
            assert resp.headers.get("Retry-After") == "2"
        finally:
            db._pool_sem.release()


def test_demo_multi_user_switching_and_isolated_limits(tmp_path, monkeypatch):
    monkeypatch.setenv("SUBMIT_RATE_LIMIT_PER_MIN", "1")
    with _make_client(tmp_path, monkeypatch) as client:
        u1 = client.post("/api/auth/demo", json={"account": "student"}).json()
        u2 = client.post("/api/auth/demo", json={"account": "tester2"}).json()
        u3 = client.post("/api/auth/demo", json={"account": "tester3"}).json()
        assert u1["user"]["nickname"] == "aws_student"
        assert u1["user"]["is_admin"] is True
        assert u2["user"]["nickname"] == "cloud_tester2"
        assert u2["user"]["is_admin"] is False
        assert u3["user"]["nickname"] == "cloud_tester3"
        assert u3["user"]["is_admin"] is False
        assert len({u1["user"]["id"], u2["user"]["id"], u3["user"]["id"]}) == 3
        assert client.post("/api/auth/demo", json={"account": "unknown"}).status_code == 404

        h1 = {"Authorization": f"Bearer {u1['token']}"}
        h2 = {"Authorization": f"Bearer {u2['token']}"}
        assert client.post("/api/submit", headers=h1, json={"problem_id": "P1", "code": "print(1)\n"}).status_code == 202
        assert client.post("/api/submit", headers=h1, json={"problem_id": "P1", "code": "print(1)\n"}).status_code == 429
        # Switching to tester2 keeps rate-limit / SOAR isolation per user.
        assert client.post("/api/submit", headers=h2, json={"problem_id": "P1", "code": "print(1)\n"}).status_code == 202

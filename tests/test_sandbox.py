from __future__ import annotations

import os
import tempfile
from pathlib import Path

from backend.problems_seed import PROBLEMS_SEED
from judge.sandbox import (
    check_code_safety,
    evaluate_submission,
    load_local_testcases,
    run_single_testcase,
)

TESTCASES_DIR = Path(__file__).resolve().parent.parent / "testcases"


def test_ast_blocks_dangerous_code():
    malicious_samples = [
        "import os\nos.system('id')",
        "from subprocess import Popen\nPopen(['ls'])",
        "import socket",
        "open('/etc/passwd').read()",
        "eval('1+1')",
        "exec('print(1)')",
        "__import__('os').listdir('.')",
        "print([].__class__.__bases__[0].__subclasses__())",
        "import gc\nprint(gc.get_objects())",
        "import sqlite3\nsqlite3.connect(':memory:')",
        "import ftplib",
        "print(().__class__.__dict__)",
    ]
    for code in malicious_samples:
        reason = check_code_safety(code)
        assert reason is not None, f"Expected block for: {code}"

    res = evaluate_submission("import os\nprint(os.environ)", [{"tc_id": "1", "input": "", "expected": ""}])
    assert res["status"] == "SECURITY_BLOCKED"
    assert res["passed"] == 0
    assert res["results"] == []


def test_ast_allows_safe_solution():
    assert check_code_safety(
        "import math\nfrom collections import Counter\nimport heapq\na, b = map(int, input().split())\nprint(a + b)"
    ) is None


def test_clean_env_strips_aws_credentials(monkeypatch):
    monkeypatch.setenv("AWS_SESSION_TOKEN", "SUPER_SECRET_SANDBOX_TOKEN")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "AKIA_TEST_SECRET")
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "probe.py"
        script.write_text(
            "import os\nprint(os.environ.get('AWS_SESSION_TOKEN', 'STRIPPED'), os.environ.get('AWS_ACCESS_KEY_ID', 'STRIPPED'))\n",
            encoding="utf-8",
        )
        res = run_single_testcase(script, tmp, "", "STRIPPED STRIPPED", timeout_sec=2.0)
    assert res["status"] == "ACCEPTED"


def test_verdict_classification():
    tcs = [{"tc_id": "1", "input": "3 5\n", "expected": "8"}]

    wa = evaluate_submission("print(999)", tcs)
    assert wa["status"] == "WRONG_ANSWER"
    assert wa["passed"] == 0

    tle = evaluate_submission("while True:\n    pass\n", tcs, timeout_sec=0.5)
    assert tle["status"] == "TIME_LIMIT_EXCEEDED"

    # Fail-fast stops after first TLE testcase rather than burning timeout * N.
    multi_tcs = [
        {"tc_id": "1", "input": "", "expected": ""},
        {"tc_id": "2", "input": "", "expected": ""},
        {"tc_id": "3", "input": "", "expected": ""},
    ]
    tle_fast = evaluate_submission("while True:\n    pass\n", multi_tcs, timeout_sec=0.3)
    assert tle_fast["status"] == "TIME_LIMIT_EXCEEDED"
    assert len(tle_fast["results"]) == 1

    re_div = evaluate_submission("print(1 // 0)", tcs)
    assert re_div["status"] == "RUNTIME_ERROR"

    re_syntax = evaluate_submission("def broken(:\n", tcs)
    assert re_syntax["status"] == "RUNTIME_ERROR"

    # Output bomb exceeding 64KB cap is rejected cleanly.
    out_bomb = evaluate_submission("print('A' * 100000)\n", tcs)
    assert out_bomb["status"] == "RUNTIME_ERROR"
    assert "출력 크기 제한 초과" in out_bomb["message"]


def test_all_reference_solutions_pass_all_testcases():
    for problem in PROBLEMS_SEED:
        pid = problem["id"]
        tcs = load_local_testcases(TESTCASES_DIR, pid)
        assert len(tcs) == 4
        res = evaluate_submission(str(problem["starter_code"]), tcs, timeout_sec=3.0)
        assert res["status"] == "ACCEPTED", f"{pid} failed: {res}"
        assert res["passed"] == 4


def test_javascript_sandbox_security_and_all_reference_solutions():
    import json
    import subprocess
    from backend.problems_seed import get_starter_code_js

    js_sandbox = Path(__file__).resolve().parent.parent / "judge_js" / "sandbox.js"

    def run_js(code: str, tcs: list, timeout_sec: float = 3.0) -> dict:
        proc = subprocess.run(
            ["node", str(js_sandbox)],
            input=json.dumps({"code": code, "testcases": tcs, "timeout_sec": timeout_sec}),
            text=True,
            capture_output=True,
            check=True,
        )
        return json.loads(proc.stdout)

    # Layer 1 blocks dangerous modules, process.env, eval, and prototype escapes.
    for bad in (
        "const cp = require('child_process'); cp.execSync('id');",
        "const fs = require('fs'); console.log(fs.readFileSync('/etc/passwd', 'utf8'));",
        "console.log(process.env.AWS_SESSION_TOKEN);",
        "eval('1+1');",
        "this.constructor.constructor('return process')();",
    ):
        res = run_js(bad, [{"tc_id": "1", "input": "", "expected": ""}], timeout_sec=1.0)
        assert res["status"] == "SECURITY_BLOCKED", f"Expected block for: {bad}"

    # Output bomb & TLE fail-fast.
    bomb = run_js("console.log('A'.repeat(100000));", [{"tc_id": "1", "input": "", "expected": ""}], timeout_sec=1.0)
    assert bomb["status"] == "RUNTIME_ERROR"
    tle = run_js(
        "while (true) {}",
        [{"tc_id": "1", "input": "", "expected": ""}, {"tc_id": "2", "input": "", "expected": ""}],
        timeout_sec=0.5,
    )
    assert tle["status"] == "TIME_LIMIT_EXCEEDED" and len(tle["results"]) == 1

    # All P1..P4 JavaScript reference solutions pass all 4 testcases.
    for problem in PROBLEMS_SEED:
        pid = str(problem["id"])
        tcs = load_local_testcases(TESTCASES_DIR, pid)
        res = run_js(get_starter_code_js(pid), tcs, timeout_sec=3.0)
        assert res["status"] == "ACCEPTED" and res["passed"] == 4, f"JS {pid} failed: {res}"

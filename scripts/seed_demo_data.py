#!/usr/bin/env python3
"""Pre-seed realistic back-data into a deployed Online Code Judge (AWS or LOCAL_MODE=1).

Populates RDS (users, submissions, leaderboard, contest scoreboard, plagiarism pair),
DynamoDB (verdicts + SOAR cooldown item), S3 archive, CloudWatch metrics/Logs Insights,
and AWS WAFv2 SQLi block metrics using Python stdlib only.

Usage:
  python3 scripts/seed_demo_data.py https://<api-id>.execute-api.us-east-1.amazonaws.com
  python3 scripts/seed_demo_data.py http://127.0.0.1:8000 --skip-waf
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple


SEED_USERS = [
    ("alice@judge.dev", "SeedPass123!", "alice_py"),
    ("bob@judge.dev", "SeedPass123!", "bob_js"),
    ("carol@judge.dev", "SeedPass123!", "carol_algo"),
    ("dave@judge.dev", "SeedPass123!", "dave_copy"),
    ("eve@judge.dev", "SeedPass123!", "eve_attacker"),
]

SOLUTIONS_PY = {
    "P1": "a, b = map(int, input().split())\nans = a + b\nprint(ans)\n",
    "P2": (
        "n = int(input())\n"
        "if n < 2:\n    print(0)\n"
        "else:\n"
        "    s = [True] * (n + 1)\n    s[0] = s[1] = False\n"
        "    for i in range(2, int(n ** 0.5) + 1):\n"
        "        if s[i]:\n            for j in range(i * i, n + 1, i): s[j] = False\n"
        "    print(sum(s))\n"
    ),
    "P5": (
        "t = int(input())\n"
        "for _ in range(t):\n"
        "    s = ''.join(c.lower() for c in input() if c.isalnum())\n"
        "    print('YES' if s == s[::-1] else 'NO')\n"
    ),
    "P6": (
        "import bisect\n"
        "n = int(input())\narr = list(map(int, input().split()))\n"
        "q = int(input())\n"
        "for x in map(int, input().split()):\n"
        "    i = bisect.bisect_left(arr, x)\n"
        "    print(1 if i < n and arr[i] == x else 0)\n"
    ),
    "P8": (
        "from collections import deque\n"
        "n, m = map(int, input().split())\ng = [input().strip() for _ in range(n)]\n"
        "if g[0][0] == '1' or g[n-1][m-1] == '1': print(-1)\n"
        "else:\n"
        "    d = [[-1]*m for _ in range(n)]\n    d[0][0] = 1\n    q = deque([(0, 0)])\n"
        "    while q:\n"
        "        r, c = q.popleft()\n"
        "        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):\n"
        "            nr, nc = r+dr, c+dc\n"
        "            if 0<=nr<n and 0<=nc<m and g[nr][nc]=='0' and d[nr][nc]==-1:\n"
        "                d[nr][nc] = d[r][c] + 1\n                q.append((nr, nc))\n"
        "    print(d[n-1][m-1])\n"
    ),
}

# Structurally identical to SOLUTIONS_PY["P1"] with renamed variables -> flags 100% plagiarism.
PLAGIARIZED_P1_PY = "# renamed copy for plagiarism demo\nx, y = map(int, input().split())\ntotal = x + y\nprint(total)\n"

SOLUTIONS_JS = {
    "P1": "const [a, b] = readInput().trim().split(/\\s+/).map(Number);\nconsole.log(a + b);\n",
    "P5": (
        "const lines = readInput().trim().split(/\\r?\\n/);\n"
        "for (let i = 1; i <= Number(lines[0]); i++) {\n"
        "  const s = (lines[i] || '').toLowerCase().replace(/[^a-z0-9]/g, '');\n"
        "  console.log(s === s.split('').reverse().join('') ? 'YES' : 'NO');\n"
        "}\n"
    ),
}


def _request(
    base_url: str,
    method: str,
    path: str,
    body: Optional[Dict[str, Any]] = None,
    token: str = "",
    timeout: float = 15.0,
) -> Tuple[int, Any]:
    url = base_url.rstrip("/") + path
    headers = {"Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            return exc.code, json.loads(raw)
        except json.JSONDecodeError:
            return exc.code, raw


def _login_or_register(base_url: str, email: str, password: str, nickname: str) -> str:
    code, res = _request(base_url, "POST", "/api/auth/register", {
        "email": email, "password": password, "nickname": nickname,
    })
    if code in (200, 201) and isinstance(res, dict) and res.get("token"):
        return str(res["token"])
    code, res = _request(base_url, "POST", "/api/auth/login", {"email": email, "password": password})
    if code == 200 and isinstance(res, dict) and res.get("token"):
        return str(res["token"])
    raise RuntimeError(f"Auth failed for {email}: HTTP {code} {res}")


def _submit_and_wait(
    base_url: str,
    token: str,
    problem_id: str,
    code: str,
    language: str = "python",
    max_wait_sec: float = 25.0,
) -> Tuple[int, Dict[str, Any]]:
    status_code, sub = _request(base_url, "POST", "/api/submit", {
        "problem_id": problem_id, "code": code, "language": language,
    }, token=token)
    if status_code != 202:
        return status_code, sub if isinstance(sub, dict) else {"raw": sub}
    sub_id = sub["submission_id"]
    deadline = time.monotonic() + max_wait_sec
    while time.monotonic() < deadline:
        sc, st = _request(base_url, "GET", f"/api/status/{sub_id}", token=token)
        if sc == 200 and isinstance(st, dict) and st.get("status") != "PENDING":
            return 200, st
        time.sleep(0.6)
    return 202, {"submission_id": sub_id, "status": "PENDING"}


def seed(base_url: str, skip_waf: bool = False, skip_tle: bool = False) -> Dict[str, Any]:
    print(f"==> [1/5] Checking health at {base_url}...")
    sc, health = _request(base_url, "GET", "/api/health")
    if sc != 200:
        raise RuntimeError(f"Health check failed: HTTP {sc} {health}")
    print(f"    Health OK: {health}")

    print("==> [2/5] Creating/logging in 5 realistic student accounts...")
    tokens: Dict[str, str] = {}
    for email, pw, nick in SEED_USERS:
        tokens[nick] = _login_or_register(base_url, email, pw, nick)
    print(f"    Ready accounts: {', '.join(tokens)}")

    print("==> [3/5] Submitting multi-language verdicts (AC/WA/TLE + Contest + Plagiarism pair)...")
    jobs: List[Tuple[str, str, str, str]] = [
        # alice_py: strong contest participant (1 WA then AC on P1, AC on P2/P5/P6)
        ("alice_py", "P1", "print(999)\n", "python"),
        ("alice_py", "P1", SOLUTIONS_PY["P1"], "python"),
        ("alice_py", "P2", SOLUTIONS_PY["P2"], "python"),
        ("alice_py", "P5", SOLUTIONS_PY["P5"], "python"),
        ("alice_py", "P6", SOLUTIONS_PY["P6"], "python"),
        # bob_js: JavaScript Node.js 20 participant (AC on P1/P5, WA on P2)
        ("bob_js", "P1", SOLUTIONS_JS["P1"], "javascript"),
        ("bob_js", "P5", SOLUTIONS_JS["P5"], "javascript"),
        ("bob_js", "P2", "console.log(0);\n", "javascript"),
        # carol_algo: solves P1, P2, P8 (BFS)
        ("carol_algo", "P1", SOLUTIONS_PY["P1"], "python"),
        ("carol_algo", "P2", SOLUTIONS_PY["P2"], "python"),
        ("carol_algo", "P8", SOLUTIONS_PY["P8"], "python"),
        # dave_copy: structurally identical P1 copy (triggers Plagiarism 100%)
        ("dave_copy", "P1", PLAGIARIZED_P1_PY, "python"),
        ("dave_copy", "P5", "print('NO')\n", "python"),
    ]
    if not skip_tle:
        jobs.append(("carol_algo", "P2", "while True:\n    pass\n", "python"))

    counts: Dict[str, int] = {}
    for nick, pid, code, lang in jobs:
        sc, res = _submit_and_wait(base_url, tokens[nick], pid, code, lang)
        verdict = res.get("status", f"HTTP_{sc}")
        counts[verdict] = counts.get(verdict, 0) + 1
        print(f"    {nick:13s} | {pid} | {lang:10s} -> {verdict}")

    print("==> [4/5] Generating SECURITY_BLOCKED + SOAR 3-strike auto-ban for eve_attacker...")
    attacks = [
        ("P1", "import os\nos.system('cat /etc/passwd')\n", "python"),
        ("P1", "import os\nprint(os.environ.get('AWS_SESSION_TOKEN', ''))\n", "python"),
        ("P1", "const cp = require('child_process');\ncp.execSync('id');\n", "javascript"),
    ]
    for pid, code, lang in attacks:
        sc, res = _submit_and_wait(base_url, tokens["eve_attacker"], pid, code, lang)
        verdict = res.get("status", f"HTTP_{sc}")
        counts[verdict] = counts.get(verdict, 0) + 1
        print(f"    eve_attacker  | {pid} | {lang:10s} -> {verdict}")
    # 4th attempt checks SOAR cooldown (403 in local / after EventBridge Lambda in AWS).
    sc4, _res4 = _request(base_url, "POST", "/api/submit", {
        "problem_id": "P1", "code": "print(1)\n", "language": "python",
    }, token=tokens["eve_attacker"])
    print(f"    eve_attacker  | 4th submit (SOAR check) -> HTTP {sc4}")

    print("==> [5/5] Seeding ALB Multi-AZ burst (10x /api/whoami) & WAF SQLi metrics...")
    az_hits: Dict[str, int] = {}
    for _ in range(10):
        sc, who = _request(base_url, "GET", "/api/whoami")
        if sc == 200 and isinstance(who, dict):
            key = f"{who.get('az')}/{who.get('instance_id')}"
            az_hits[key] = az_hits.get(key, 0) + 1
    waf_blocked = 0
    if not skip_waf:
        for i in range(4):
            sc, _ = _request(base_url, "GET", f"/api/problems?id={i}'+OR+'1'='1")
            if sc == 403:
                waf_blocked += 1

    print("\n=== Back-Data Seed Summary ===")
    print(f"  Verdict counts : {counts}")
    print(f"  ALB AZ hits    : {az_hits}")
    print(f"  WAF SQLi 403   : {waf_blocked}/4")
    print("  Demo account (demo@judge.dev) untouched and ready for live/video demo!")
    return {"verdicts": counts, "az_hits": az_hits, "waf_blocked": waf_blocked, "soar_4th_http": sc4}


def main() -> None:
    parser = argparse.ArgumentParser(description="Pre-seed back-data for Online Code Judge demo.")
    parser.add_argument("base_url", help="Deployed API Gateway HTTPS URL or http://127.0.0.1:8000")
    parser.add_argument("--skip-waf", action="store_true", help="Skip WAF SQLi 403 probes (e.g. local mode)")
    parser.add_argument("--skip-tle", action="store_true", help="Skip 3s TLE submission for faster seeding")
    args = parser.parse_args()
    seed(args.base_url, skip_waf=args.skip_waf, skip_tle=args.skip_tle)


if __name__ == "__main__":
    main()

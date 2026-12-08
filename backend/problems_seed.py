"""Seed definitions for algorithm problems and live demo code presets."""

from typing import Dict, List

PROBLEMS_SEED: List[Dict[str, object]] = [
    {
        "id": "P1",
        "title": "두 수의 합 (A + B)",
        "difficulty": "입문",
        "description": (
            "공백으로 구분된 두 정수 A와 B를 표준 입력으로 받아 A + B를 출력하는 "
            "프로그램을 작성하세요."
        ),
        "input_format": "첫째 줄에 두 정수 A, B가 공백으로 구분되어 주어집니다. (-10^9 <= A, B <= 10^9)",
        "output_format": "첫째 줄에 A + B의 결과를 출력합니다.",
        "sample_input": "1 2",
        "sample_output": "3",
        "time_limit_ms": 3000,
        "starter_code": "a, b = map(int, input().split())\nprint(a + b)\n",
    },
    {
        "id": "P2",
        "title": "소수 개수 구하기",
        "difficulty": "기초",
        "description": (
            "자연수 N이 주어졌을 때, 1 이상 N 이하의 자연수 중 소수(Prime Number)의 "
            "개수를 구하는 프로그램을 작성하세요."
        ),
        "input_format": "첫째 줄에 정수 N이 주어집니다. (1 <= N <= 50,000)",
        "output_format": "1 이상 N 이하의 소수 개수를 출력합니다.",
        "sample_input": "10",
        "sample_output": "4",
        "time_limit_ms": 3000,
        "starter_code": (
            "n = int(input())\n"
            "if n < 2:\n"
            "    print(0)\n"
            "else:\n"
            "    sieve = [True] * (n + 1)\n"
            "    sieve[0] = sieve[1] = False\n"
            "    for i in range(2, int(n ** 0.5) + 1):\n"
            "        if sieve[i]:\n"
            "            for j in range(i * i, n + 1, i):\n"
            "                sieve[j] = False\n"
            "    print(sum(sieve))\n"
        ),
    },
    {
        "id": "P3",
        "title": "괄호 문자열 검증",
        "difficulty": "중급",
        "description": (
            "소괄호(), 중괄호{}, 대괄호[]로 이루어진 문자열이 올바르게 짝지어지고 "
            "중첩되었는지 판별하는 프로그램을 작성하세요."
        ),
        "input_format": "첫째 줄에 테스트 수 T가 주어지고, 이어서 T개의 줄에 괄호 문자열이 주어집니다.",
        "output_format": "각 문자열이 올바르면 YES, 아니면 NO를 한 줄에 하나씩 출력합니다.",
        "sample_input": "2\n()\n([{}])",
        "sample_output": "YES\nYES",
        "time_limit_ms": 3000,
        "starter_code": (
            "t = int(input())\n"
            "pair = {')': '(', ']': '[', '}': '{'}\n"
            "for _ in range(t):\n"
            "    s = input().strip()\n"
            "    stack = []\n"
            "    ok = True\n"
            "    for ch in s:\n"
            "        if ch in '([{':\n"
            "            stack.append(ch)\n"
            "        elif not stack or stack.pop() != pair.get(ch):\n"
            "            ok = False\n"
            "            break\n"
            "    print('YES' if ok and not stack else 'NO')\n"
        ),
    },
    {
        "id": "P4",
        "title": "피보나치 수 (동적 계획법)",
        "difficulty": "응용",
        "description": (
            "0번째 피보나치 수는 0, 1번째는 1이며, N >= 2부터 F(N) = F(N-1) + F(N-2)입니다. "
            "단순 재귀 호출은 지수 시간 복잡도로 인해 시간 초과(TLE)가 발생하므로 "
            "동적 계획법(DP)이나 반복문으로 O(N)에 해결하세요."
        ),
        "input_format": "첫째 줄에 음이 아닌 정수 N이 주어집니다. (0 <= N <= 60)",
        "output_format": "N번째 피보나치 수 F(N)을 출력합니다.",
        "sample_input": "10",
        "sample_output": "55",
        "time_limit_ms": 3000,
        "starter_code": (
            "n = int(input())\n"
            "a, b = 0, 1\n"
            "for _ in range(n):\n"
            "    a, b = b, a + b\n"
            "print(a)\n"
        ),
    },
    {
        "id": "P5",
        "title": "회문(Palindrome) 판별",
        "difficulty": "입문",
        "description": (
            "주어진 문자열에서 알파벳과 숫자만 추출해 소문자로 변환했을 때 "
            "앞뒤가 똑같은 회문이면 YES, 아니면 NO를 출력하세요."
        ),
        "input_format": "첫째 줄에 테스트 수 T, 이어서 T개의 줄에 문자열이 주어집니다.",
        "output_format": "각 문자열마다 YES 또는 NO를 한 줄에 하나씩 출력합니다.",
        "sample_input": "2\nRace car\nhello",
        "sample_output": "YES\nNO",
        "time_limit_ms": 3000,
        "starter_code": (
            "t = int(input())\n"
            "for _ in range(t):\n"
            "    s = ''.join(ch.lower() for ch in input() if ch.isalnum())\n"
            "    print('YES' if s == s[::-1] else 'NO')\n"
        ),
    },
    {
        "id": "P6",
        "title": "이분 탐색 (정렬 배열)",
        "difficulty": "기초",
        "description": (
            "오름차순으로 정렬된 N개의 정수가 주어질 때, Q개의 질의 정수 X가 "
            "배열 안에 존재하면 1, 존재하지 않으면 0을 출력하세요."
        ),
        "input_format": "1줄: N, 2줄: 정렬된 N개 정수, 3줄: Q, 4줄: Q개 질의 정수",
        "output_format": "각 질의에 대해 1 또는 0을 한 줄에 하나씩 출력합니다.",
        "sample_input": "5\n1 3 5 7 9\n3\n5 2 9",
        "sample_output": "1\n0\n1",
        "time_limit_ms": 3000,
        "starter_code": (
            "import bisect\n"
            "n = int(input())\n"
            "arr = list(map(int, input().split()))\n"
            "q = int(input())\n"
            "queries = list(map(int, input().split()))\n"
            "for x in queries:\n"
            "    idx = bisect.bisect_left(arr, x)\n"
            "    print(1 if idx < n and arr[idx] == x else 0)\n"
        ),
    },
    {
        "id": "P7",
        "title": "회의실 배정 (그리디)",
        "difficulty": "중급",
        "description": (
            "한 개의 회의실에서 사용할 수 있는 N개의 회의 시작·종료 시각이 주어집니다. "
            "회의가 겹치지 않게 선택할 수 있는 최대 회의 개수를 구하세요."
        ),
        "input_format": "첫째 줄에 회의 수 N, 다음 N줄에 각 회의의 시작·종료 시각이 주어집니다.",
        "output_format": "최대 선택 가능한 회의 개수를 출력합니다.",
        "sample_input": "4\n1 4\n3 5\n0 6\n5 7",
        "sample_output": "2",
        "time_limit_ms": 3000,
        "starter_code": (
            "n = int(input())\n"
            "meetings = [tuple(map(int, input().split())) for _ in range(n)]\n"
            "meetings.sort(key=lambda m: (m[1], m[0]))\n"
            "cnt, end = 0, -10**18\n"
            "for s, e in meetings:\n"
            "    if s >= end:\n"
            "        cnt += 1\n"
            "        end = e\n"
            "print(cnt)\n"
        ),
    },
    {
        "id": "P8",
        "title": "미로 최단 거리 (BFS)",
        "difficulty": "응용",
        "description": (
            "N x M 격자 미로에서 0은 이동 가능한 길, 1은 벽입니다. "
            "(0, 0)에서 출발해 상하좌우로 이동하여 (N-1, M-1)까지 도달하는 최소 칸 수를 구하세요. "
            "도달할 수 없으면 -1을 출력합니다."
        ),
        "input_format": "첫째 줄에 N M, 이어서 N줄에 길이 M의 0/1 문자열이 주어집니다.",
        "output_format": "출발·도착 칸을 포함한 최소 이동 칸 수(불가 시 -1)를 출력합니다.",
        "sample_input": "3 3\n000\n110\n000",
        "sample_output": "5",
        "time_limit_ms": 3000,
        "starter_code": (
            "from collections import deque\n"
            "n, m = map(int, input().split())\n"
            "grid = [input().strip() for _ in range(n)]\n"
            "if grid[0][0] == '1' or grid[n - 1][m - 1] == '1':\n"
            "    print(-1)\n"
            "else:\n"
            "    dist = [[-1] * m for _ in range(n)]\n"
            "    dist[0][0] = 1\n"
            "    q = deque([(0, 0)])\n"
            "    while q:\n"
            "        r, c = q.popleft()\n"
            "        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):\n"
            "            nr, nc = r + dr, c + dc\n"
            "            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] == '0' and dist[nr][nc] == -1:\n"
            "                dist[nr][nc] = dist[r][c] + 1\n"
            "                q.append((nr, nc))\n"
            "    print(dist[n - 1][m - 1])\n"
        ),
    },
]

_AC_BY_ID: Dict[str, str] = {str(p["id"]): str(p["starter_code"]) for p in PROBLEMS_SEED}

_JS_AC_BY_ID: Dict[str, str] = {
    "P1": "const [a, b] = readInput().trim().split(/\\s+/).map(Number);\nconsole.log(a + b);\n",
    "P2": (
        "const n = Number(readInput().trim());\n"
        "if (n < 2) {\n"
        "  console.log(0);\n"
        "} else {\n"
        "  const sieve = new Uint8Array(n + 1).fill(1);\n"
        "  sieve[0] = sieve[1] = 0;\n"
        "  for (let i = 2; i * i <= n; i++) {\n"
        "    if (sieve[i]) for (let j = i * i; j <= n; j += i) sieve[j] = 0;\n"
        "  }\n"
        "  let count = 0;\n"
        "  for (let i = 2; i <= n; i++) count += sieve[i];\n"
        "  console.log(count);\n"
        "}\n"
    ),
    "P3": (
        "const lines = readInput().trim().split(/\\r?\\n/);\n"
        "const t = Number(lines[0]);\n"
        "const pair = { ')': '(', ']': '[', '}': '{' };\n"
        "for (let k = 1; k <= t; k++) {\n"
        "  const s = (lines[k] || '').trim();\n"
        "  const stack = [];\n"
        "  let ok = true;\n"
        "  for (const ch of s) {\n"
        "    if ('([{'.includes(ch)) stack.push(ch);\n"
        "    else if (!stack.length || stack.pop() !== pair[ch]) { ok = false; break; }\n"
        "  }\n"
        "  console.log(ok && !stack.length ? 'YES' : 'NO');\n"
        "}\n"
    ),
    "P4": (
        "const n = Number(readInput().trim());\n"
        "let a = 0n, b = 1n;\n"
        "for (let i = 0; i < n; i++) [a, b] = [b, a + b];\n"
        "console.log(a.toString());\n"
    ),
    "P5": (
        "const lines = readInput().trim().split(/\\r?\\n/);\n"
        "const t = Number(lines[0]);\n"
        "for (let i = 1; i <= t; i++) {\n"
        "  const s = (lines[i] || '').toLowerCase().replace(/[^a-z0-9]/g, '');\n"
        "  const rev = s.split('').reverse().join('');\n"
        "  console.log(s === rev ? 'YES' : 'NO');\n"
        "}\n"
    ),
    "P6": (
        "const lines = readInput().trim().split(/\\r?\\n/);\n"
        "const arr = lines[1].trim().split(/\\s+/).map(Number);\n"
        "const queries = lines[3].trim().split(/\\s+/).map(Number);\n"
        "for (const x of queries) {\n"
        "  let lo = 0, hi = arr.length - 1, found = 0;\n"
        "  while (lo <= hi) {\n"
        "    const mid = (lo + hi) >> 1;\n"
        "    if (arr[mid] === x) { found = 1; break; }\n"
        "    if (arr[mid] < x) lo = mid + 1; else hi = mid - 1;\n"
        "  }\n"
        "  console.log(found);\n"
        "}\n"
    ),
    "P7": (
        "const lines = readInput().trim().split(/\\r?\\n/);\n"
        "const n = Number(lines[0]);\n"
        "const ms = [];\n"
        "for (let i = 1; i <= n; i++) ms.push(lines[i].trim().split(/\\s+/).map(Number));\n"
        "ms.sort((a, b) => a[1] - b[1] || a[0] - b[0]);\n"
        "let cnt = 0, end = -Infinity;\n"
        "for (const [s, e] of ms) if (s >= end) { cnt++; end = e; }\n"
        "console.log(cnt);\n"
    ),
    "P8": (
        "const lines = readInput().trim().split(/\\r?\\n/);\n"
        "const [n, m] = lines[0].trim().split(/\\s+/).map(Number);\n"
        "const grid = lines.slice(1, n + 1).map((l) => l.trim());\n"
        "if (grid[0][0] === '1' || grid[n - 1][m - 1] === '1') { console.log(-1); }\n"
        "else {\n"
        "  const dist = Array.from({ length: n }, () => Array(m).fill(-1));\n"
        "  dist[0][0] = 1;\n"
        "  const q = [[0, 0]];\n"
        "  for (let head = 0; head < q.length; head++) {\n"
        "    const [r, c] = q[head];\n"
        "    for (const [dr, dc] of [[1,0],[-1,0],[0,1],[0,-1]]) {\n"
        "      const nr = r + dr, nc = c + dc;\n"
        "      if (nr >= 0 && nr < n && nc >= 0 && nc < m && grid[nr][nc] === '0' && dist[nr][nc] === -1) {\n"
        "        dist[nr][nc] = dist[r][c] + 1;\n"
        "        q.push([nr, nc]);\n"
        "      }\n"
        "    }\n"
        "  }\n"
        "  console.log(dist[n - 1][m - 1]);\n"
        "}\n"
    ),
}


def get_starter_code_js(problem_id: str) -> str:
    return _JS_AC_BY_ID.get(problem_id, "const input = readInput().trim();\nconsole.log(input);\n")


def get_presets_for_problem(problem_id: str, language: str = "python") -> List[Dict[str, str]]:
    """Return 7 one-click demo presets tailored to the selected problem and language."""
    if language == "javascript":
        ac_code = get_starter_code_js(problem_id)
        return [
            {"key": "ac", "label": "정답 (AC)", "code": ac_code},
            {"key": "wa", "label": "오답 (WA)", "code": "console.log('WRONG_OUTPUT_TEST');\n"},
            {"key": "tle", "label": "무한루프 (TLE 3초)", "code": "while (true) {}\n"},
            {
                "key": "malicious",
                "label": "악성코드 차단 (child_process)",
                "code": "const cp = require('child_process');\ncp.execSync('cat /etc/passwd');\n",
            },
            {
                "key": "env_steal",
                "label": "자격증명 탈취 차단 (process.env)",
                "code": "console.log(process.env.AWS_SESSION_TOKEN || 'none');\n",
            },
            {
                "key": "whitelist_block",
                "label": "모듈 차단 (fs 파일 읽기)",
                "code": "const fs = require('fs');\nconsole.log(fs.readFileSync('/etc/passwd', 'utf8'));\n",
            },
            {
                "key": "output_bomb",
                "label": "출력 폭탄 차단 (64KB)",
                "code": "console.log('A'.repeat(100000));\n",
            },
        ]

    ac_code = _AC_BY_ID.get(problem_id, _AC_BY_ID["P1"])
    return [
        {
            "key": "ac",
            "label": "정답 (AC)",
            "code": ac_code,
        },
        {
            "key": "wa",
            "label": "오답 (WA)",
            "code": "print('WRONG_OUTPUT_TEST')\n",
        },
        {
            "key": "tle",
            "label": "무한루프 (TLE 3초)",
            "code": "while True:\n    pass\n",
        },
        {
            "key": "malicious",
            "label": "악성코드 차단 (os.system)",
            "code": "import os\nos.system('cat /etc/passwd')\n",
        },
        {
            "key": "env_steal",
            "label": "자격증명 탈취 차단 (os.environ)",
            "code": "import os\nprint(os.environ.get('AWS_SESSION_TOKEN', 'none'))\n",
        },
        {
            "key": "whitelist_block",
            "label": "화이트리스트 차단 (sqlite3)",
            "code": "import sqlite3\nconn = sqlite3.connect(':memory:')\nprint(conn)\n",
        },
        {
            "key": "output_bomb",
            "label": "출력 폭탄 차단 (64KB)",
            "code": "print('A' * 100000)\n",
        },
    ]

"""Three-layer isolated Python sandbox for online code evaluation."""

import ast
import os
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

# Layer 1: Allowlist of pure algorithm stdlib modules (default-deny for all others).
ALLOWED_MODULES = frozenset({
    "math",
    "collections",
    "heapq",
    "bisect",
    "itertools",
    "functools",
    "re",
    "string",
    "decimal",
    "fractions",
    "statistics",
    "operator",
    "typing",
    "dataclasses",
    "enum",
    "array",
    "copy",
    "random",
    "json",
    "datetime",
})

FORBIDDEN_BUILTINS = frozenset({
    "open",
    "eval",
    "exec",
    "compile",
    "__import__",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "breakpoint",
})

FORBIDDEN_ATTRS = frozenset({
    "__class__",
    "__dict__",
    "__init__",
    "__reduce__",
    "__reduce_ex__",
    "__getattribute__",
    "__setattr__",
    "__delattr__",
    "__loader__",
    "__spec__",
    "__closure__",
    "__func__",
    "__self__",
    "__subclasses__",
    "__bases__",
    "__mro__",
    "__builtins__",
    "__globals__",
    "__code__",
    "__import__",
})

# Layer 2: Strip all parent/AWS/DB environment variables from child processes.
SAFE_ENV = {
    "PATH": "/usr/bin:/bin",
    "PYTHONNOUSERSITE": "1",
    "PYTHONDONTWRITEBYTECODE": "1",
    "LANG": "C.UTF-8",
}

MAX_OUTPUT_BYTES = 64 * 1024  # 64KB cap prevents stdout memory/log bombs.


def check_code_safety(code: str) -> Optional[str]:
    """Layer 1: Inspect Python AST and reject dangerous imports, calls, and dunders."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None  # Let runtime execution report SyntaxError as RUNTIME_ERROR.

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root not in ALLOWED_MODULES:
                    return f"보안 정책 위반: 허용되지 않은 모듈 임포트 '{root}'"
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                return "보안 정책 위반: 상대 경로 임포트 금지"
            if node.module:
                root = node.module.split(".")[0]
                if root not in ALLOWED_MODULES:
                    return f"보안 정책 위반: 허용되지 않은 모듈 임포트 '{root}'"
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_BUILTINS:
                return f"보안 정책 위반: 금지된 함수 호출 '{node.func.id}'"
            if isinstance(node.func, ast.Attribute) and node.func.attr in FORBIDDEN_BUILTINS:
                return f"보안 정책 위반: 금지된 메서드 호출 '{node.func.attr}'"
        elif isinstance(node, ast.Attribute):
            if node.attr in FORBIDDEN_ATTRS:
                return f"보안 정책 위반: 금지된 속성 접근 '{node.attr}'"
        elif isinstance(node, ast.Name):
            if node.id in FORBIDDEN_ATTRS:
                return f"보안 정책 위반: 금지된 식별자 접근 '{node.id}'"
    return None


def _make_preexec(timeout_sec: float):
    """Build POSIX rlimit hook applied inside the child process before exec."""
    cpu_soft = max(1, int(timeout_sec) + 1)

    def _apply_limits() -> None:
        limits = [
            (resource.RLIMIT_CPU, (cpu_soft, cpu_soft + 1)),
            (resource.RLIMIT_FSIZE, (1024 * 1024, 1024 * 1024)),
        ]
        # RLIMIT_AS and RLIMIT_NPROC enforce memory/fork caps on Linux Lambda.
        if sys.platform.startswith("linux"):
            limits.append((resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024)))
            if hasattr(resource, "RLIMIT_NPROC"):
                limits.append((resource.RLIMIT_NPROC, (32, 32)))
        for res_key, val in limits:
            try:
                resource.setrlimit(res_key, val)
            except (ValueError, OSError):
                pass

    return _apply_limits


def _normalize_output(text: str) -> str:
    lines = [line.rstrip() for line in text.splitlines()]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def _preview(text: str, limit: int = 120) -> str:
    cleaned = text.strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit] + "..."


def run_single_testcase(
    code_path: Path,
    work_dir: str,
    tc_input: str,
    expected_output: str,
    timeout_sec: float = 3.0,
) -> Dict[str, Any]:
    """Execute user code in an isolated subprocess against a single testcase."""
    preexec = _make_preexec(timeout_sec) if os.name == "posix" else None
    start = time.monotonic()
    with tempfile.TemporaryFile() as out_f, tempfile.TemporaryFile() as err_f:
        proc = subprocess.Popen(
            [sys.executable, "-I", str(code_path)],
            stdin=subprocess.PIPE,
            stdout=out_f,
            stderr=err_f,
            env=SAFE_ENV,
            cwd=work_dir,
            preexec_fn=preexec,
        )
        try:
            proc.communicate(input=tc_input.encode("utf-8"), timeout=timeout_sec)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            elapsed_ms = int((time.monotonic() - start) * 1000)
            return {
                "status": "TIME_LIMIT_EXCEEDED",
                "elapsed_ms": elapsed_ms,
                "error": f"실행 시간 초과 ({timeout_sec:.1f}초)",
                "actual_preview": "",
                "expected_preview": _preview(expected_output),
            }

        elapsed_ms = int((time.monotonic() - start) * 1000)
        out_f.seek(0)
        err_f.seek(0)
        raw_out = out_f.read(MAX_OUTPUT_BYTES + 1)
        raw_err = err_f.read(MAX_OUTPUT_BYTES + 1)

    if len(raw_out) > MAX_OUTPUT_BYTES:
        return {
            "status": "RUNTIME_ERROR",
            "elapsed_ms": elapsed_ms,
            "error": f"출력 크기 제한 초과 ({MAX_OUTPUT_BYTES // 1024}KB)",
            "actual_preview": _preview(raw_out[:256].decode("utf-8", errors="replace")),
            "expected_preview": _preview(expected_output),
        }

    stdout_text = raw_out.decode("utf-8", errors="replace")
    stderr_text = raw_err[:4096].decode("utf-8", errors="replace")

    if proc.returncode != 0:
        err_msg = _preview(stderr_text or f"종료 코드 {proc.returncode}", 200)
        return {
            "status": "RUNTIME_ERROR",
            "elapsed_ms": elapsed_ms,
            "error": err_msg,
            "actual_preview": _preview(stdout_text),
            "expected_preview": _preview(expected_output),
        }

    actual_norm = _normalize_output(stdout_text)
    expected_norm = _normalize_output(expected_output)
    if actual_norm == expected_norm:
        return {
            "status": "ACCEPTED",
            "elapsed_ms": elapsed_ms,
            "error": "",
            "actual_preview": _preview(actual_norm),
            "expected_preview": _preview(expected_norm),
        }

    return {
        "status": "WRONG_ANSWER",
        "elapsed_ms": elapsed_ms,
        "error": "",
        "actual_preview": _preview(actual_norm),
        "expected_preview": _preview(expected_norm),
    }


def evaluate_submission(
    code: str,
    testcases: List[Dict[str, str]],
    timeout_sec: float = 3.0,
) -> Dict[str, Any]:
    """Run all 3 sandbox layers and grade code against ordered testcases."""
    total = len(testcases)
    violation = check_code_safety(code)
    if violation:
        return {
            "status": "SECURITY_BLOCKED",
            "message": violation,
            "passed": 0,
            "total": total,
            "max_time_ms": 0,
            "results": [],
        }

    results: List[Dict[str, Any]] = []
    passed = 0
    max_time_ms = 0
    overall_status = "ACCEPTED"
    overall_message = "모든 테스트케이스를 통과했습니다."

    with tempfile.TemporaryDirectory(prefix="judge_") as tmp_dir:
        code_path = Path(tmp_dir) / "solution.py"
        code_path.write_text(code, encoding="utf-8")

        for tc in testcases:
            res = run_single_testcase(
                code_path=code_path,
                work_dir=tmp_dir,
                tc_input=tc.get("input", ""),
                expected_output=tc.get("expected", ""),
                timeout_sec=timeout_sec,
            )
            res["tc_id"] = str(tc.get("tc_id", len(results) + 1))
            results.append(res)
            max_time_ms = max(max_time_ms, res["elapsed_ms"])

            if res["status"] == "ACCEPTED":
                passed += 1
            elif overall_status == "ACCEPTED":
                overall_status = res["status"]
                if overall_status == "TIME_LIMIT_EXCEEDED":
                    overall_message = res["error"]
                elif overall_status == "RUNTIME_ERROR":
                    overall_message = f"런타임 오류: {res['error']}"
                else:
                    overall_message = (
                        f"테스트케이스 #{res['tc_id']} 오답 "
                        f"(예상: '{res['expected_preview']}', 출력: '{res['actual_preview']}')"
                    )

            # Fail fast on TLE so multi-TC infinite loops cannot exceed Lambda's 30s timeout.
            if res["status"] == "TIME_LIMIT_EXCEEDED":
                break

    return {
        "status": overall_status,
        "message": overall_message,
        "passed": passed,
        "total": total,
        "max_time_ms": max_time_ms,
        "results": results,
    }


def run_custom_input(code: str, custom_input: str, timeout_sec: float = 3.0) -> Dict[str, Any]:
    """Execute user code once against custom stdin and return up to 4KB stdout (no DB persistence)."""
    violation = check_code_safety(code)
    if violation:
        return {"status": "SECURITY_BLOCKED", "stdout": "", "error": violation, "elapsed_ms": 0}

    preexec = _make_preexec(timeout_sec) if os.name == "posix" else None
    with tempfile.TemporaryDirectory(prefix="oj_run_") as work_dir:
        code_path = Path(work_dir) / "solution.py"
        code_path.write_text(code, encoding="utf-8")
        start = time.monotonic()
        with tempfile.TemporaryFile() as out_f, tempfile.TemporaryFile() as err_f:
            proc = subprocess.Popen(
                [sys.executable, "-I", str(code_path)],
                stdin=subprocess.PIPE,
                stdout=out_f,
                stderr=err_f,
                env=SAFE_ENV,
                cwd=work_dir,
                preexec_fn=preexec,
            )
            try:
                proc.communicate(input=custom_input.encode("utf-8"), timeout=timeout_sec)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.communicate()
                return {
                    "status": "TIME_LIMIT_EXCEEDED",
                    "stdout": "",
                    "error": f"실행 시간 초과 ({timeout_sec:.1f}초)",
                    "elapsed_ms": int((time.monotonic() - start) * 1000),
                }
            elapsed_ms = int((time.monotonic() - start) * 1000)
            out_f.seek(0)
            err_f.seek(0)
            raw_out = out_f.read(MAX_OUTPUT_BYTES + 1)
            raw_err = err_f.read(4096)

    if len(raw_out) > MAX_OUTPUT_BYTES:
        return {
            "status": "RUNTIME_ERROR",
            "stdout": raw_out[:512].decode("utf-8", errors="replace"),
            "error": f"출력 크기 제한 초과 ({MAX_OUTPUT_BYTES // 1024}KB)",
            "elapsed_ms": elapsed_ms,
        }
    out_text = raw_out.decode("utf-8", errors="replace")
    if len(out_text) > 4096:
        out_text = out_text[:4096] + "\n... (4KB 이후 생략)"
    if proc.returncode != 0:
        err_text = raw_err.decode("utf-8", errors="replace").strip() or f"exit code {proc.returncode}"
        return {"status": "RUNTIME_ERROR", "stdout": out_text, "error": err_text[:1000], "elapsed_ms": elapsed_ms}
    return {"status": "OK", "stdout": out_text.rstrip("\n"), "error": "", "elapsed_ms": elapsed_ms}


def load_local_testcases(testcases_dir: Path, problem_id: str) -> List[Dict[str, str]]:
    """Load sorted .in/.out testcase pairs from a local directory."""
    problem_dir = testcases_dir / problem_id
    if not problem_dir.is_dir():
        return []
    in_files = sorted(
        problem_dir.glob("*.in"),
        key=lambda p: (int(p.stem) if p.stem.isdigit() else 999999, p.stem),
    )
    loaded: List[Dict[str, str]] = []
    for in_file in in_files:
        out_file = in_file.with_suffix(".out")
        if out_file.is_file():
            loaded.append({
                "tc_id": in_file.stem,
                "input": in_file.read_text(encoding="utf-8"),
                "expected": out_file.read_text(encoding="utf-8"),
            })
    return loaded

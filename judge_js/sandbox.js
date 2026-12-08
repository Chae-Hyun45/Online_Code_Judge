'use strict';

/**
 * Three-layer isolated JavaScript (Node.js 20) sandbox for online code evaluation.
 * Mirrors judge/sandbox.py verdict contract and security guarantees using Node stdlib only.
 */

const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');

const MAX_OUTPUT_BYTES = 64 * 1024; // 64KB cap prevents stdout memory/log bombs.

// Layer 2: Strip all parent/AWS/DB environment variables from child processes.
const SAFE_ENV = {
  PATH: '/usr/bin:/bin',
  LANG: 'C.UTF-8',
  NODE_OPTIONS: '',
};

// Layer 1: Static security rules (default-deny module loading, runtime/process/prototype escapes).
const SECURITY_RULES = [
  [/\brequire\s*\(/, "보안 정책 위반: 모듈 로드('require') 금지 (표준 입력은 readInput() 사용)"],
  [/\bimport\s*\(/, "보안 정책 위반: 동적 'import()' 금지"],
  [/(?:^|[;\n])\s*import\s+(?:[\w*{}\s,]+\s+from\s+)?['"]/, "보안 정책 위반: 모듈 'import' 금지"],
  [/\bprocess\b/, "보안 정책 위반: 'process' 객체 접근 금지"],
  [/\bchild_process\b/, "보안 정책 위반: 'child_process' 접근 금지"],
  [/\b(?:eval|Function)\s*\(/, "보안 정책 위반: 동적 코드 실행('eval'/'Function') 금지"],
  [/\b(?:globalThis|global)\b/, "보안 정책 위반: 전역 객체 접근 금지"],
  [/\b(?:fetch|XMLHttpRequest|WebSocket)\b/, "보안 정책 위반: 네트워크 API 접근 금지"],
  [/\b(?:__proto__|constructor|prototype|Reflect|Proxy)\b/, "보안 정책 위반: 금지된 메타/프로토타입 속성 접근"],
];

function stripCommentsAndStrings(code) {
  // Replace comments with spaces; keep string literals empty so keywords inside data aren't misread
  // EXCEPT require('...') / import '...' which we check on comment-stripped code first.
  return code
    .replace(/\/\*[\s\S]*?\*\//g, ' ')
    .replace(/\/\/[^\n]*/g, ' ');
}

function checkCodeSafety(code) {
  const noComments = stripCommentsAndStrings(code);
  // Check import/require before stripping string contents so `import 'fs'` is caught.
  for (const [re, msg] of SECURITY_RULES.slice(0, 3)) {
    if (re.test(noComments)) return msg;
  }
  const noStrings = noComments
    .replace(/'(?:\\.|[^'\\])*'/g, "''")
    .replace(/"(?:\\.|[^"\\])*"/g, '""');
  for (const [re, msg] of SECURITY_RULES.slice(3)) {
    if (re.test(noStrings)) return msg;
  }
  return null;
}

function normalizeOutput(text) {
  const lines = String(text).split(/\r?\n/).map((l) => l.replace(/[ \t]+$/, ''));
  while (lines.length && lines[lines.length - 1] === '') lines.pop();
  return lines.join('\n');
}

function preview(text, limit = 120) {
  const cleaned = String(text).trim();
  return cleaned.length <= limit ? cleaned : cleaned.slice(0, limit) + '...';
}

// Executed inside an isolated child `node` process (SAFE_ENV + 192MB heap cap + vm context without codegen).
const CHILD_RUNNER = `'use strict';
const fs = require('fs');
const vm = require('vm');
const util = require('util');

const MAX_BYTES = ${MAX_OUTPUT_BYTES};
const codePath = process.argv[2];
const timeoutMs = Number(process.argv[3]) || 3000;
const userCode = fs.readFileSync(codePath, 'utf8');
const stdinData = fs.readFileSync(0, 'utf8');

let outBytes = 0;
function emit(line) {
  const buf = Buffer.from(line + '\\n', 'utf8');
  outBytes += buf.length;
  if (outBytes > MAX_BYTES) {
    process.stdout.write(buf.subarray(0, Math.max(0, MAX_BYTES + 1 - (outBytes - buf.length))));
    process.exit(99);
  }
  process.stdout.write(buf);
}

const safeConsole = Object.freeze({
  log: (...args) => emit(util.format(...args)),
  error: (...args) => process.stderr.write(util.format(...args) + '\\n'),
});

const ctx = vm.createContext(
  {
    readInput: () => stdinData,
    console: safeConsole,
  },
  { codeGeneration: { strings: false, wasm: false } }
);

try {
  vm.runInContext(userCode, ctx, { filename: 'solution.js', timeout: timeoutMs });
} catch (err) {
  if (err && err.code === 'ERR_SCRIPT_EXECUTION_TIMEOUT') {
    process.exit(124);
  }
  process.stderr.write((err && (err.stack || err.message) ? (err.stack || err.message) : String(err)) + '\\n');
  process.exit(1);
}
`;

function runSingleTestcase(runnerPath, codePath, workDir, tcInput, expectedOutput, timeoutSec = 3.0) {
  const timeoutMs = Math.max(500, Math.round(timeoutSec * 1000));
  const start = Date.now();
  const proc = spawnSync(
    process.execPath,
    ['--max-old-space-size=192', runnerPath, codePath, String(timeoutMs)],
    {
      input: tcInput,
      encoding: 'utf8',
      env: SAFE_ENV,
      cwd: workDir,
      timeout: timeoutMs + 250,
      killSignal: 'SIGKILL',
      maxBuffer: MAX_OUTPUT_BYTES + 4096,
    }
  );
  const elapsedMs = Date.now() - start;

  if ((proc.error && proc.error.code === 'ETIMEDOUT') || proc.status === 124 || proc.signal === 'SIGKILL') {
    return {
      status: 'TIME_LIMIT_EXCEEDED',
      elapsed_ms: elapsedMs,
      error: `실행 시간 초과 (${timeoutSec.toFixed(1)}초)`,
      actual_preview: '',
      expected_preview: preview(expectedOutput),
    };
  }

  const rawOut = proc.stdout || '';
  const rawErr = proc.stderr || '';
  if (proc.status === 99 || Buffer.byteLength(rawOut, 'utf8') > MAX_OUTPUT_BYTES || (proc.error && proc.error.code === 'ENOBUFS')) {
    return {
      status: 'RUNTIME_ERROR',
      elapsed_ms: elapsedMs,
      error: `출력 크기 제한(${Math.floor(MAX_OUTPUT_BYTES / 1024)}KB) 초과`,
      actual_preview: preview(rawOut),
      expected_preview: preview(expectedOutput),
    };
  }

  if (proc.status !== 0) {
    return {
      status: 'RUNTIME_ERROR',
      elapsed_ms: elapsedMs,
      error: preview(rawErr || (proc.error ? proc.error.message : `exit code ${proc.status}`), 300),
      actual_preview: preview(rawOut),
      expected_preview: preview(expectedOutput),
    };
  }

  if (normalizeOutput(rawOut) === normalizeOutput(expectedOutput)) {
    return {
      status: 'ACCEPTED',
      elapsed_ms: elapsedMs,
      error: '',
      actual_preview: preview(rawOut),
      expected_preview: preview(expectedOutput),
    };
  }

  return {
    status: 'WRONG_ANSWER',
    elapsed_ms: elapsedMs,
    error: '출력 결과가 기대값과 일치하지 않습니다.',
    actual_preview: preview(rawOut),
    expected_preview: preview(expectedOutput),
  };
}

function evaluateSubmission(code, testcases, timeoutSec = 3.0) {
  const violation = checkCodeSafety(code);
  if (violation) {
    return {
      status: 'SECURITY_BLOCKED',
      message: violation,
      passed: 0,
      total: testcases.length,
      max_time_ms: 0,
      results: [],
    };
  }

  const workDir = fs.mkdtempSync(path.join(os.tmpdir(), 'oj_js_'));
  try {
    const codePath = path.join(workDir, 'solution.js');
    const runnerPath = path.join(workDir, '__runner.js');
    fs.writeFileSync(codePath, code, 'utf8');
    fs.writeFileSync(runnerPath, CHILD_RUNNER, 'utf8');

    const results = [];
    let passed = 0;
    let maxTimeMs = 0;
    let overallStatus = 'ACCEPTED';
    let firstError = '';

    for (let i = 0; i < testcases.length; i++) {
      const tc = testcases[i];
      const tcId = String(tc.tc_id || i + 1);
      const res = runSingleTestcase(runnerPath, codePath, workDir, tc.input, tc.expected, timeoutSec);
      res.tc_id = tcId;
      results.push(res);
      maxTimeMs = Math.max(maxTimeMs, res.elapsed_ms);

      if (res.status === 'ACCEPTED') {
        passed += 1;
      } else {
        if (overallStatus === 'ACCEPTED') {
          overallStatus = res.status;
          firstError = res.error;
        }
        if (res.status === 'TIME_LIMIT_EXCEEDED') {
          overallStatus = 'TIME_LIMIT_EXCEEDED';
          firstError = res.error;
          break; // Fail-fast on TLE to conserve Lambda execution time.
        }
      }
    }

    const message =
      overallStatus === 'ACCEPTED'
        ? `모든 테스트케이스(${passed}/${testcases.length})를 통과했습니다!`
        : firstError || `${passed}/${testcases.length} 테스트케이스 통과 (${overallStatus})`;

    return {
      status: overallStatus,
      message,
      passed,
      total: testcases.length,
      max_time_ms: maxTimeMs,
      results,
    };
  } finally {
    fs.rmSync(workDir, { recursive: true, force: true });
  }
}

function runCustomInput(code, customInput, timeoutSec = 3.0) {
  const violation = checkCodeSafety(code);
  if (violation) {
    return { status: 'SECURITY_BLOCKED', stdout: '', error: violation, elapsed_ms: 0 };
  }
  const workDir = fs.mkdtempSync(path.join(os.tmpdir(), 'oj_js_run_'));
  try {
    const codePath = path.join(workDir, 'solution.js');
    const runnerPath = path.join(workDir, '__runner.js');
    fs.writeFileSync(codePath, code, 'utf8');
    fs.writeFileSync(runnerPath, CHILD_RUNNER, 'utf8');
    const timeoutMs = Math.max(500, Math.round(timeoutSec * 1000));
    const start = Date.now();
    const proc = spawnSync(
      process.execPath,
      ['--max-old-space-size=192', runnerPath, codePath, String(timeoutMs)],
      {
        input: String(customInput || ''),
        encoding: 'utf8',
        env: SAFE_ENV,
        cwd: workDir,
        timeout: timeoutMs + 250,
        killSignal: 'SIGKILL',
        maxBuffer: MAX_OUTPUT_BYTES + 4096,
      }
    );
    const elapsedMs = Date.now() - start;
    if ((proc.error && proc.error.code === 'ETIMEDOUT') || proc.status === 124 || proc.signal === 'SIGKILL') {
      return { status: 'TIME_LIMIT_EXCEEDED', stdout: '', error: `실행 시간 초과 (${timeoutSec.toFixed(1)}초)`, elapsed_ms: elapsedMs };
    }
    const rawOut = proc.stdout || '';
    const rawErr = proc.stderr || '';
    if (proc.status === 99 || Buffer.byteLength(rawOut, 'utf8') > MAX_OUTPUT_BYTES || (proc.error && proc.error.code === 'ENOBUFS')) {
      return { status: 'RUNTIME_ERROR', stdout: rawOut.slice(0, 512), error: `출력 크기 제한(${Math.floor(MAX_OUTPUT_BYTES / 1024)}KB) 초과`, elapsed_ms: elapsedMs };
    }
    const outText = rawOut.length > 4096 ? rawOut.slice(0, 4096) + '\n... (4KB 이후 생략)' : rawOut;
    if (proc.status !== 0) {
      return { status: 'RUNTIME_ERROR', stdout: outText, error: (rawErr || `exit code ${proc.status}`).trim().slice(0, 1000), elapsed_ms: elapsedMs };
    }
    return { status: 'OK', stdout: outText.replace(/\n$/, ''), error: '', elapsed_ms: elapsedMs };
  } finally {
    fs.rmSync(workDir, { recursive: true, force: true });
  }
}

module.exports = {
  MAX_OUTPUT_BYTES,
  SAFE_ENV,
  checkCodeSafety,
  evaluateSubmission,
  runCustomInput,
};

// CLI entrypoint used by LOCAL_MODE=1 backend and pytest so AWS & local share one sandbox.
if (require.main === module) {
  const payload = JSON.parse(fs.readFileSync(0, 'utf8'));
  const result = payload.mode === 'run'
    ? runCustomInput(String(payload.code || ''), String(payload.custom_input || ''), Number(payload.timeout_sec) || 3.0)
    : evaluateSubmission(
        String(payload.code || ''),
        Array.isArray(payload.testcases) ? payload.testcases : [],
        Number(payload.timeout_sec) || 3.0
      );
  process.stdout.write(JSON.stringify(result));
}

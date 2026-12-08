# Online Code Judge

An online programming contest and practice platform that evaluates untrusted contestant code against problem testcases, tracks contest rankings, and enforces automated abuse controls.

## Language

### Evaluation & Execution

**Submission**:
A contestant's formal solution attempt for a Published Problem that is durably queued, evaluated against all official testcases, recorded in history, and counted toward rankings.
_Avoid_: Run, job, code check

**Test Run**:
An ephemeral execution of contestant code against user-supplied input that returns output immediately without recording history or affecting rankings.
_Avoid_: Custom submission, dry-run submission, preview judge

**Verification Run**:
An automated evaluation of an author's reference solution against newly uploaded testcases to prove a problem is solvable before contestants can see it.
_Avoid_: Admin submission, test submission

**Verdict**:
The final outcome assigned to a Submission (`ACCEPTED`, `WRONG_ANSWER`, `TIME_LIMIT_EXCEEDED`, `RUNTIME_ERROR`, `SECURITY_BLOCKED`, or `SYSTEM_ERROR`).
_Avoid_: Result code, judge status

### Problem Lifecycle

**Validating Problem**:
A newly submitted problem whose testcases and reference solution are currently undergoing a Verification Run and are hidden from contestants.
_Avoid_: Draft problem, pending problem

**Published Problem**:
A problem that has passed its Verification Run and is open for contestant Submissions and Test Runs.
_Avoid_: Active problem, live problem

**Quarantined Problem**:
A problem withheld from contestants because its Verification Run failed or errored.
_Avoid_: Broken problem, failed problem, deleted problem

### Operations & Protection

**Cooldown**:
A temporary suspension preventing a contestant from making Submissions or Test Runs after repeated `SECURITY_BLOCKED` violations.
_Avoid_: Account ban, rate limit

**Degraded Mode**:
An operating state during relational database outages in which contestants can still browse Published Problems, execute Test Runs, and enqueue Submissions while leaderboard and history updates are deferred until recovery.
_Avoid_: Maintenance mode, read-only outage

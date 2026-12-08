# 15주차 기말 발표 및 5단계 라이브 시연 런북

> **대상 환경**: **AWS Academy Learner Lab (ALLv2)** · 장기 보존형 (발표 전날 배포·SNS 구독·리허설 완료 권장)  
> **참고**: [SANDBOX_ENVIRONMENT.md](file:///Users/hun/Online_Code_Judge/docs/SANDBOX_ENVIRONMENT.md) · [SPEC_AND_IMPLEMENTATION.md](file:///Users/hun/Online_Code_Judge/docs/SPEC_AND_IMPLEMENTATION.md)

## 1. 발표 구성 (교수님 가이드라인 4단계)
1. **프로젝트는 무엇인가**: 임의의 사용자 코드(Python 3.11 / JavaScript Node.js 20) 실행 위험을 해결하기 위해 **SQS+DLQ 기반 비동기 큐 + 언어별 Lambda MicroVM 3중 격리**를 적용한 온라인 코드 채점 플랫폼.
2. **아키텍처 4축 구성**: `01-network.yaml` + `02-platform.yaml` 2-스택 IaC, **17개 AWS 서비스**를 4축(경계 보안 `API GW + WAFv2 + ALB` · 탄력성 `EC2 ASG 2→6` · 격리 채점 `SQS+DLQ → Lambda 4+4+2` · 자가 치유 `DDB 직접 판정 + RDS 서킷 브레이커 + SOAR/2분 Sweeper`)으로 설명.
3. **구현 방식**: 언어별 3중 보안 격리, Secrets Manager 시크릿 분리, DynamoDB 전 인스턴스 공유 Rate Limit(`429`), Bounded DB Pool(`8`개) + 인메모리 `TTLCache`, 무상태 JWT(`Degraded Mode`), CloudWatch MetricFilter·Logs Insights·SNS 경보.
4. **실제 시연**: 아래 5단계 순서대로 실시간(및 비상용 `LOCAL_MODE=1`) 시연 (차단 테스트를 후반 배치 + `차단·제한 해제` 버튼으로 리허설 꼬임 방지).

---

## 2. 발표 전 사전 체크 (전날 배포 + 발표 15분 전 점검)
1. **Learner Lab `Start Lab`** 클릭 → AWS 옆 원 초록색 확인(EC2 자동 재시작 대기 약 1~2분).
2. **API Gateway HTTPS URL** 접속 확인 (`https://<api-id>.execute-api.us-east-1.amazonaws.com`).
3. **SNS 이메일 구독 확인**: 배포 시 입력한 이메일에서 `Confirm subscription` 완료 상태 확인.
4. **콘솔 탭 미리 열기**: CloudWatch Dashboard · CloudWatch Logs Insights · SQS(`online-judge-judge-python`, `dlq`) · DynamoDB(`online-judge-submissions`) · WAFv2.
5. **Scale-Out 타이밍 팁**: ASG CPU 40% 초과 후 오프라인 Wheel 번들로 `~40초` 내 신규 인스턴스가 기동되지만 CloudWatch 집계 시간(1~2분)을 고려해 **[2단계] 직후** `CPU 부하 시작`을 먼저 눌러두면 **[3단계]**에서 확장 결과를 바로 보여줄 수 있음.
6. **비상 폴백**: 네트워크 장애 시 로컬에서 `LOCAL_MODE=1 python3 -m uvicorn backend.app:app --port 8000`으로 전체 기능 동일 시연 가능.

---

## 3. 5단계 라이브 시연 대본

### [1단계] 경계 보안 증명: API Gateway HTTPS · AWS WAFv2 SQLi 차단 · ALB 직접 접근 차단 (`403`)
- **동작**:
  1. **ALB 직접 우회 차단 (`403`)**:
     ```bash
     curl -i http://<ALB_DNS>/api/health
     ```
     → **`HTTP/1.1 403 Forbidden`** (`Direct ALB access forbidden. Use API Gateway HTTPS endpoint.`) 확인.
  2. **AWS WAFv2 SQL Injection 실제 차단 (`403`)**:
     ```bash
     curl -i "https://<API_GW_DOMAIN>/api/problems?id=1'+OR+'1'='1"
     ```
     → **AWS Managed SQLi Rule에 의해 `403 Forbidden` 차단** 확인.
  3. **정상 HTTPS 경로 (`200 OK`)**:
     ```bash
     curl -i "https://<API_GW_DOMAIN>/api/health"
     ```
- **발표 멘트**: *"Learner Lab에서 CloudFront가 차단돼 있어 API Gateway HTTP API로 관리형 HTTPS를 제공하고, 뒷단 ALB에 AWS WAFv2(48KB Body 상한 포함)와 `X-Origin-Verify` 헤더 게이트를 이중 배치했습니다. `/api/submit`은 `ScopeDownStatement`로 제외해 코드 제출 오탐을 막고, 코드 보안은 Lambda 샌드박스가 전담합니다."*

### [2단계] 멀티 언어 채점 (Python + Node.js) & Scale-Out 사전 트리거
- **동작**:
  1. 우측 상단 **데모 1클릭 로그인** 클릭 (`aws_student`).
  2. 문제 `P2 (소수 개수 구하기)` 또는 `P8 (미로 최단 거리 BFS)` 선택 → **테스트 실행 (Run)** 클릭 → `Python 3.11` **정답 (AC)** 제출 → `ACCEPTED (4/4)` 및 **실행시간 백분위(상위 %)**, **`AC` 배지** 확인.
  3. 언어 선택기를 **`JavaScript (Node 20)`**로 전환 → **정답 (AC)** 프리셋 제출 → `SQS javascript 큐 → Node.js 20 Lambda → DynamoDB 직접 갱신` 경로로 `ACCEPTED (4/4)` 확인.
  4. **시스템 상태 · 부하 테스트** 탭에서 `CPU 부하 시작 (30초)` 클릭해 ASG Scale-Out 집계를 미리 시작.
- **발표 멘트**: *"Python과 JavaScript를 별도 SQS 큐와 Lambda 런타임으로 분리했고, `4+4+2=10` 동시성 격벽으로 제출이 폭주해도 `/api/run`과 `SOAR` 슬롯이 고갈되지 않습니다."*

### [3단계] 고가용성(ALB 20회 Burst) · 카오스 장애 자가 치유 · Scale-Out 확인
- **동작**:
  1. 상단 **ALB 분산 테스트 (20회)** 클릭 → 2개 AZ의 서로 다른 `instance_id` 분포 차트와 평균 응답시간(ms) 시연.
  2. **시스템 상태 · 부하 테스트** 탭에서 실시간 관제 카드(EC2 Inflight/방어 카운트, RDS Circuit Breaker & DB Pool `active/8`, Cache 히트율, SQS·DLQ 깊이 및 `4+4+2` 격벽) 및 ASG `2 → 6` 확장 확인 후:
     - **DLQ 독성 작업 격리 & 원클릭 Redrive 복구**: `DLQ 독성 작업 주입` 클릭 → `SYSTEM_ERROR` 종결 및 DLQ 격리(`1건`) 즉시 확인 → `DLQ 복구 (Redrive)` 클릭 → 본 큐 재투입 후 `ACCEPTED` 자동 복구 확인.
     - **RDS 장애 시뮬레이션 (Degraded Mode 무중단)**: `RDS 장애 시뮬레이션 (25초)` 클릭 → 서킷 브레이커 `OPEN`(`DEGRADED`) 상태에서도 문제 열람·커스텀 `Run`·코드 제출(`ACCEPTED`, `rds_synced=false`)이 멈추지 않음을 시연 → `RDS 복구 + 지연 동기화` 클릭해 누적 제출분 RDS 자동 반영 확인.

### [4단계] 3중 보안 격리 · SOAR 60초 자동 차단 · Rate Limit (429) & 즉시 해제
- **동작**:
  1. **무한루프 (TLE)** 프리셋 제출 → 3초 후 `TIME_LIMIT_EXCEEDED` 판정(후속 TC fail-fast 중단).
  2. **악성코드 (`os.system` / JS `child_process`)** · **자격증명 탈취 (`os.environ` / `process.env`)** · **출력 폭탄 (`64KB`)** 제출 → `SECURITY_BLOCKED` 확인 및 관리자 이메일 수신함에서 **SNS 실시간 경보 메일** 확인.
  3. 악성코드 3회 누적 시 EventBridge → SOAR Lambda가 DynamoDB **60초 쿨다운**을 기록해 4번째 제출을 `403` 차단, 이어서 `Rate Limit (429) 확인`으로 분당 20회 초과 `429` 차단 시연 후 **`차단·제한 해제`** 버튼으로 즉시 원복.

### [5단계] 관리자 문제 출제(`Verification Run`) · CloudWatch Logs Insights · CloudFormation IaC
- **동작**:
  1. **관리자 (출제 · 표절)** 탭에서 기본 JSON(`P9 두 배 출력`)으로 **`등록 + 레퍼런스 검증`** 클릭 → `VALIDATING → PUBLISHED` 검증 확인 (오답 레퍼런스 시 `QUARANTINED` 자동 격리). *(표절 검사·ICPC 스코어보드는 필요 시 간단히 화면만 소개)*
  2. **CloudWatch Dashboard & Logs Insights**: 대시보드 그래프 확인 후 Logs Insights 저장 쿼리(`online-judge/verdict-distribution-by-language`, `online-judge/security-blocked-top-users`, `online-judge/problem-latency-p95`) 실행.
  3. **CloudFormation & SSM**: `online-judge-network` / `online-judge-platform` 스택과 `deploy.sh`(기본 `dev` 단일 NAT, `ENV=prod` 2-NAT)/`teardown.sh` 원클릭 IaC를 보여주며 마무리.

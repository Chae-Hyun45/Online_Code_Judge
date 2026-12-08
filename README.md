# AWS 격리 샌드박스 기반 온라인 코드 채점 시스템

> **AWS Academy Learner Lab (ALLv2)** 환경 제약에 맞춰 설계·구현한 **멀티 언어(Python 3.11 · Node.js 20) 실시간 코딩 테스트 & 자가 치유(Self-Healing) 격리 채점 플랫폼**

17개 핵심 AWS 서비스와 2-스택 CloudFormation IaC를 결합해, 신뢰할 수 없는 사용자 코드 실행 위험을 호스트 웹 서버로부터 완전히 분리하고, RDS 장애·제출 폭주·독성 작업(DLQ)·반복 보안 공격까지 무중단·자동 복구하는 클라우드 네이티브 온라인 저지(Online Code Judge)입니다.

---

## 주요 특징 요약

- **다중 계층 경계 보안 & Zero-SSH**: `API Gateway (HTTP API)`가 관리형 HTTPS와 Stage Throttling(`200/100`), `X-Origin-Verify` 헤더를 주입하며, 뒷단 `ALB`는 `AWS WAFv2`(`48KB` Body 상한 · Forwarded-IP Rate Limit `1500/60s` · SQLi/Common Managed Rules, `/api/submit`·`/api/run` 오탐 방지 `ScopeDownStatement`)와 직접 접근 `403` 게이트로 보호됩니다. 퍼블릭 Bastion/SSH(22번) 없이 `SSM Session Manager`로 접속을 일원화했습니다.
- **언어별 3중 보안 샌드박스 (Non-VPC Lambda MicroVM)**: `Python 3.11`(`judge/sandbox.py`: AST 허용 모듈 화이트리스트 + 금지 내장함수/속성 차단 + `resource` 제한 및 환경변수 격리)과 `Node.js 20`(`judge_js/sandbox.js`: 정적 보안 규칙 + `SAFE_ENV` + `64KB` 출력 상한 + 자식 프로세스 격리)을 비VPC Lambda에서 실행해 호스트 EC2 및 Private DB 침투 경로를 원천 차단합니다.
- **Lambda `4+4+2=10` 동시성 격벽 & 자가 치유 파이프라인**: Learner Lab 동시 실행 한도(`10`)를 `Python SQS(4) + JS SQS(4) + 실시간 예비(2)`로 격리해 제출 폭주 중에도 `/api/run`·`SOAR`·출제 검증이 멈추지 않습니다([ADR-0002](docs/adr/0002-lambda-concurrency-bulkhead-in-learner-lab.md)). Judge Lambda가 `DynamoDB`에 최종 판정을 직접 기록(`rds_synced=false`)하고 `S3`에는 30일 감사 로그만 적재하며([ADR-0001](docs/adr/0001-direct-judge-verdict-persistence.md)), `maxReceiveCount=2` DLQ 격리·2분 주기 `EventBridge Sweeper`·원클릭 `DLQ Redrive`로 무한 `PENDING`을 제거합니다.
- **고속 Scale-Out (`Min 2 → Max 6`) & Degraded Mode**: 오프라인 Linux Wheel 번들로 EC2 부팅 시간을 `~40초`로 단축하고 CPU Target Tracking(40%) + 지연(`>1.5s`) 기반 `Step Scaling(+2)`을 적용했습니다. 인메모리 `TTLCache` + 인스턴스당 DB 연결 상한(`BoundedSemaphore(8)`, `6×8=48 < RDS 66`)으로 RDS를 보호하며, RDS 장애 시에도 무상태 JWT 기반 **서킷 브레이커(`Degraded Mode`)**로 문제 열람·테스트 실행(`Run`)·제출 큐잉을 유지하고 복구 후 지연 동기화합니다.
- **SOAR 자동 대응 · 출제 검증(`Verification Run`) · 대회 기능**: `SECURITY_BLOCKED` 3회 누적 시 `EventBridge → SOAR Lambda`가 DynamoDB에 `60초 Cooldown`(`403`)을 적용하고 `SNS` 이메일 경보를 발송합니다. 관리자 문제 출제는 `VALIDATING` 비공개 등록 후 `Verification Run Lambda` 통과 시에만 `PUBLISHED`로 전환되며(실패 시 `QUARANTINED` 격리), ICPC 스코어보드·코드 유사도(표절) 탐지·실시간 카오스 시연 패널을 제공합니다.

---

## 시스템 아키텍처

![System Architecture](docs/architecture_diagram.png)

> 상세 아키텍처 흐름도와 설계 근거는 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) 및 [docs/SPEC_AND_IMPLEMENTATION.md](docs/SPEC_AND_IMPLEMENTATION.md)에서 확인할 수 있습니다.

### 17개 핵심 AWS 서비스 구성 (4축)

| 축 | AWS 서비스 | 핵심 역할 및 구현 |
| :--- | :--- | :--- |
| **경계 보안 · 네트워크** | **Amazon API Gateway (HTTP API)** | 관리형 HTTPS 진입점(CloudFront 대체), Stage Throttling(`200/100`), `X-Origin-Verify` 헤더 주입 |
| | **AWS WAF (WAFv2)** | Regional WebACL (`48KB` Body 상한 / IP Rate Limit `1500/60s` / SQLi·Common, `/api/submit`·`/api/run` 제외) |
| | **Elastic Load Balancing (ALB)** | Multi-AZ 분산, `/api/health` 헬스체크, `X-Origin-Verify` 미일치 시 `403` 차단, `30s` 드레이닝 |
| | **Amazon VPC** | 2-AZ × 3-Tier(Public / Private App / Isolated DB) 6서브넷 격리, Zero-SSH SG 체이닝, DB NACL(`3306`) |
| | **VPC Gateway Endpoint** | Private App Subnet ↔ S3 / DynamoDB 무료 백본 통신 (NAT GW 우회) |
| **컴퓨팅 · 탄력성** | **Amazon EC2** | FastAPI 백엔드(`uvicorn --workers 2`) 및 동일 오리진 정적 콘솔 서빙 (`t3.micro`) |
| | **Amazon EC2 Auto Scaling** | `Min 2 / Max 6`, 오프라인 Wheel 번들(`~40s` 부팅), CPU 40% Target Tracking + `Step Scaling(+2)` |
| **비동기 격리 채점** | **Amazon SQS (+ DLQ)** | `python` / `javascript` 언어별 큐(`VisibilityTimeout: 90s`, `maxReceiveCount: 2`) → DLQ 격리 & Redrive |
| | **AWS Lambda (Py + JS + SOAR + Workflow)** | `4+4+2=10` 동시성 격벽, Non-VPC Python 3.11 & Node.js 20 샌드박스, SOAR/Sweeper, 출제 검증 |
| | **Amazon S3** | 버전관리 테스트케이스/Wheel 아티팩트(`AssetsBucket`), 제출 감사 로그(`LogsBucket`, `30일` 만료) |
| **데이터 · 자가 치유 · 관측성** | **Amazon DynamoDB** | 실시간 판정 직접 기록(`rds_synced`, 24h TTL), 전 인스턴스 공유 Rate Limit(`429`), SOAR Cooldown |
| | **Amazon RDS (MySQL 8.0)** | 회원·문제(`VALIDATING/PUBLISHED/QUARANTINED`)·제출 이력·ICPC 스코어보드 + 서킷 브레이커 |
| | **AWS Secrets Manager** | DB 비밀번호·JWT 시크릿·`X-Origin-Verify` 암호화 저장 및 앱 런타임 로드 |
| | **AWS Systems Manager (SSM)** | RDS 엔드포인트·설정(`Parameter Store`), `LatestAmiId`, `Session Manager`(Bastion 대체) |
| | **Amazon EventBridge** | `SECURITY_BLOCKED` → SOAR 60초 자동 차단 트리거 + `2분` 주기 DLQ/좀비 `PENDING` Sweeper |
| | **Amazon CloudWatch** | 대시보드, `MetricFilter` 8종, Logs Insights 저장 쿼리 3종, 알람 9종 |
| | **Amazon SNS** | 보안 차단·타임아웃·Lambda 오류/Throttle·DLQ·Sweeper·5XX 발생 시 실시간 이메일 경보 |

*(인프라 프로비저닝은 **AWS CloudFormation** 2-스택 `infra/01-network.yaml`, `infra/02-platform.yaml`로 자동화)*

---

## 기본 제공 문제 세트 (`P1` ~ `P8`)

총 8개 알고리즘 문제 × 문제당 4개 테스트케이스(**32개 TC**)가 [testcases/](testcases/) 및 [backend/problems_seed.py](backend/problems_seed.py)에 내장되어 있습니다.

| ID | 문제 제목 | 난이도 | 테스트케이스 |
| :--- | :--- | :---: | :---: |
| `P1` | 두 수의 합 (A + B) | 입문 | 4개 |
| `P2` | 소수 개수 구하기 | 기초 | 4개 |
| `P3` | 괄호 문자열 검증 | 중급 | 4개 |
| `P4` | 피보나치 수 (동적 계획법) | 응용 | 4개 |
| `P5` | 회문(Palindrome) 판별 | 입문 | 4개 |
| `P6` | 이분 탐색 (정렬 배열) | 기초 | 4개 |
| `P7` | 회의실 배정 (그리디) | 중급 | 4개 |
| `P8` | 미로 최단 거리 (BFS) | 응용 | 4개 |

---

## 기술 스택

| 영역 | 사용 기술 |
| :--- | :--- |
| **Backend API** | Python, `FastAPI 0.115.6`, `Uvicorn 0.32.1`, `PyMySQL 1.1.1`, `Boto3 1.35.70`, `PyJWT 2.10.1`, `bcrypt 4.2.1`, `Pydantic 2.10.3` |
| **Judge Sandbox** | `Python 3.11` (표준 라이브러리 + `boto3`), `Node.js 20` (표준 라이브러리 + `child_process` 격리) |
| **Frontend** | 단일 파일 HTML/CSS/JS IDE 콘솔 ([frontend/index.html](frontend/index.html) — FastAPI 동일 오리진 서빙, 적응형 폴링 `1s→2s→4s`, 실시간 관제/카오스 패널) |
| **Infra & Automation** | `AWS CloudFormation` (2-스택 IaC), `Bash` (`scripts/deploy.sh`, `scripts/teardown.sh`) |
| **Testing** | `pytest` (샌드박스 보안, API/서킷 브레이커, SQS/DDB/S3 파이프라인, CloudFormation 템플릿 검증) |

---

## 디렉터리 구조

```text
Online_Code_Judge/
├── backend/                 # FastAPI 웹 API, 무상태 JWT, TTLCache, Bounded DB Pool, 서킷 브레이커
│   ├── app.py               # REST 엔드포인트 & 정적 프론트엔드 서빙
│   ├── auth.py              # JWT 발급/검증 및 bcrypt 인증
│   ├── cache.py             # 인메모리 TTLCache
│   ├── db.py                # RDS MySQL 연결(BoundedSemaphore), 스키마 초기화, 지연 동기화
│   ├── store.py             # DynamoDB / SQS / S3 / Lambda / 로컬 폴백 통합 스토어
│   ├── plagiarism.py        # 제출 코드 유사도(표절) 분석
│   ├── problems_seed.py     # P1~P8 시드 문제 및 정답 레퍼런스 코드
│   └── requirements.txt
├── judge/                   # Python 3.11 Judge & 제어 평면 Lambda
│   ├── handler.py           # SQS 채점 / 동기 Test Run 핸들러 (DDB 직접 판정 + S3 감사 로그)
│   ├── sandbox.py           # Python 3중 격리 샌드박스 (AST 화이트리스트 + 자원/환경 격리)
│   ├── soar_handler.py      # SOAR 60초 자동 차단 + 2분 주기 DLQ/좀비 PENDING Sweeper
│   ├── workflow_handler.py  # 관리자 문제 출제 Verification Run (VALIDATING -> PUBLISHED/QUARANTINED)
│   └── requirements.txt
├── judge_js/                # Node.js 20 Judge Lambda
│   ├── handler.js           # SQS 채점 / 동기 Test Run 핸들러
│   └── sandbox.js           # Node.js 3중 격리 샌드박스 (정적 차단 + SAFE_ENV + 64KB 상한)
├── frontend/
│   └── index.html           # 단일 파일 온라인 저지 IDE & 라이브 운영/카오스 시연 콘솔
├── infra/
│   ├── 01-network.yaml      # VPC, 6서브넷, NAT(1/2), Gateway Endpoints, SG/NACL, AssetsBucket
│   └── 02-platform.yaml     # API GW, WAFv2, ALB, ASG, RDS, SQS+DLQ, Lambdas, DDB, CW, SNS, EB
├── scripts/
│   ├── deploy.sh            # 패키징, S3 업로드, 2-스택 CFN 배포 원클릭 스크립트
│   └── teardown.sh          # CloudFormation 스택 및 S3 버킷 일괄 정리 스크립트
├── testcases/               # P1~P8 문제별 입출력 테스트케이스 (총 32쌍)
├── tests/                   # pytest 자동화 테스트 (33개 케이스)
│   ├── test_sandbox.py
│   ├── test_api.py
│   ├── test_s3_pipeline.py
│   └── test_cloudformation.py
├── docs/                    # 설계/운영/시연 문서 및 아키텍처 다이어그램
│   ├── adr/                 # 아키텍처 의사결정 기록 (ADR-0001, ADR-0002)
│   ├── ARCHITECTURE.md
│   ├── SPEC_AND_IMPLEMENTATION.md
│   ├── SANDBOX_ENVIRONMENT.md
│   ├── DEMO_RUNBOOK.md
│   ├── PRESENTATION_SCRIPT.md
│   └── architecture_diagram.png
├── GLOSSARY.md              # 도메인 용어집
└── Online_Code_Judge_발표자료.pdf
```

---

## 주요 API 엔드포인트

| 분류 | Method & Path | 설명 |
| :--- | :--- | :--- |
| **인증** | `POST /api/auth/register` · `POST /api/auth/login` · `POST /api/auth/demo` | 회원가입, 로그인(JWT 발급), 원클릭 데모 로그인 |
| **문제 · 실행** | `GET /api/problems` · `GET /api/problems/{problem_id}` | 공개 문제 목록/상세 조회 (TTLCache + Degraded Mode 폴백) |
| | `POST /api/run` | 커스텀 입력 즉시 실행 (`Test Run`, 이력/랭킹 미반영) |
| | `POST /api/submit` | 공식 채점 큐잉 (`202 Accepted`, SQS + DynamoDB) |
| | `GET /api/status/{submission_id}` | 채점 상태 조회 (완료 시 RDS 지연 동기화) |
| | `GET /api/submissions` · `GET /api/submissions/{submission_id}` | 제출 이력 목록 및 상세 결과/코드 조회 |
| **대회 · 분석** | `GET /api/contests` · `GET /api/contests/{contest_id}/scoreboard` | 대회 목록 및 ICPC 스코어보드 조회 |
| | `GET /api/leaderboard` · `GET /api/admin/plagiarism` | 전체 리더보드 및 관리자 표절 의심 쌍 조회 |
| **운영 · 카오스 · 관리자** | `GET /api/health` · `GET /api/whoami` · `GET /api/system/status` | ALB 헬스체크, 인스턴스 ID 확인, EC2/RDS/SQS/DLQ 실시간 관제 |
| | `GET /api/admin/problems` · `POST /api/admin/problems` · `POST /api/admin/contests` | 관리자 문제 조회·출제(`Verification Run`)·대회 생성 |
| | `POST /api/demo/stress` · `DELETE /api/demo/stress` | ASG Scale-Out 시연용 CPU 부하 생성 및 중지 |
| | `POST /api/admin/chaos/rds-outage` · `POST /api/admin/chaos/dlq-poison` | RDS 장애(`Degraded Mode`) 및 DLQ 독성 작업 시뮬레이션 |
| | `POST /api/admin/dlq/redrive` · `POST /api/admin/rds/sync` · `POST /api/admin/limits/reset` | DLQ 원클릭 복구, RDS 지연 동기화, Cooldown/Rate Limit 해제 |

---

## 로컬 실행 및 테스트

로컬 모드(`LOCAL_MODE=1`)에서는 AWS 리소스 없이 **SQLite + 인메모리 큐 + 로컬 Python/Node.js 샌드박스**로 전체 API와 UI를 동일하게 실행·검증할 수 있습니다.

### 1. 의존성 설치
```bash
pip install -r backend/requirements.txt pytest
# JavaScript(Node.js 20) 채점·테스트를 함께 실행하려면 Node.js 20+ 필요
```

### 2. 전체 테스트 실행 (`33 passed`)
```bash
python3 -m pytest -v
```
- `tests/test_sandbox.py` (6): Python/JS 샌드박스 보안 차단(`os.system`, `child_process`, `process.env` 등) 및 TLE/출력 상한 검증
- `tests/test_api.py` (12): 인증, 채점 플로우, Rate Limit(`429`), SOAR Cooldown(`403`), RDS 장애 `Degraded Mode` 및 지연 동기화 검증
- `tests/test_s3_pipeline.py` (12): Lambda 핸들러, DynamoDB 직접 판정, S3 감사 로그, Sweeper/DLQ, 출제 `Verification Run` 검증
- `tests/test_cloudformation.py` (3): CloudFormation 2-스택 템플릿 구조, Learner Lab 제약(IAM 리소스 0개, Lambda `4+4+2` 격벽 등) 검증

### 3. 로컬 웹 서버 실행
```bash
LOCAL_MODE=1 python3 -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```
실행 후 브라우저에서 `http://127.0.0.1:8000` 에 접속합니다.

---

## AWS 배포 및 정리 (CloudFormation)

AWS CloudShell 또는 AWS CLI가 인증된 환경에서 프로젝트 루트의 스크립트를 실행합니다.

### 1. 원클릭 배포 (`scripts/deploy.sh`)
```bash
# 기본 배포 (ENV=dev: 단일 NAT Gateway로 비용 절감)
ALERT_EMAIL="your-email@example.com" bash scripts/deploy.sh

# 운영 Multi-AZ NAT 모드 (ENV=prod: NAT Gateway 2대)
ENV=prod ALERT_EMAIL="your-email@example.com" bash scripts/deploy.sh
```

| 환경변수 | 기본값 | 설명 |
| :--- | :--- | :--- |
| `ENV` | `dev` | `dev`(NAT 1대) 또는 `prod`(NAT 2대 Multi-AZ) |
| `AWS_REGION` | `us-east-1` | 배포 대상 리전 (Learner Lab: `us-east-1` / `us-west-2`) |
| `PROJECT_NAME` | `online-judge` | CloudFormation 스택 및 리소스 접두사 |
| `KEY_NAME` | `vockey` | EC2 키페어 이름 |
| `ALERT_EMAIL` | *(빈 값)* | CloudWatch 경보용 SNS 이메일 구독 주소 |

> 배포 완료 후 출력되는 `ApiGatewayUrl` (`https://...execute-api...amazonaws.com`)로 접속하고, SNS 구독 확인 이메일의 `Confirm subscription`을 클릭하면 경보 수신이 활성화됩니다.

### 2. 리소스 일괄 삭제 (`scripts/teardown.sh`)
> [!WARNING]
> Learner Lab은 장기 보존 환경이지만 **RDS와 NAT Gateway는 유휴 상태에서도 비용이 계속 과금**됩니다. 시연·작업 종료 후 예산 보호를 위해 리소스를 정리하세요.

```bash
bash scripts/teardown.sh
```

---

## 참고 문서

- [아키텍처 설계 및 17개 AWS 서비스 근거](docs/ARCHITECTURE.md)
- [프로젝트 명세 및 구현 총정리](docs/SPEC_AND_IMPLEMENTATION.md)
- [AWS Academy Learner Lab 실측 환경 명세](docs/SANDBOX_ENVIRONMENT.md)
- [5단계 라이브 시연 런북](docs/DEMO_RUNBOOK.md)
- [발표 대본](docs/PRESENTATION_SCRIPT.md) · [발표자료 PDF](Online_Code_Judge_발표자료.pdf)
- [도메인 용어집 (GLOSSARY)](GLOSSARY.md)
- [ADR-0001: Judge → DynamoDB 직접 판정 및 RDS 지연 동기화](docs/adr/0001-direct-judge-verdict-persistence.md)
- [ADR-0002: Learner Lab 환경 Lambda 4+4+2 동시성 격벽](docs/adr/0002-lambda-concurrency-bulkhead-in-learner-lab.md)

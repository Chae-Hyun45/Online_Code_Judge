# 프로젝트 명세 및 구현 총정리

> **프로젝트명**: 격리 샌드박스 기반 온라인 코드 채점 시스템 (`AWS Isolated Sandbox Code Judge`)  
> **대상 환경**: **AWS Academy Learner Lab (ALLv2)** (`us-east-1`, 장기 보존형) · [실측 환경 명세](file:///Users/hun/Online_Code_Judge/docs/SANDBOX_ENVIRONMENT.md)  
> **아키텍처**: [ARCHITECTURE.md](file:///Users/hun/Online_Code_Judge/docs/ARCHITECTURE.md) · [도메인 용어집](file:///Users/hun/Online_Code_Judge/GLOSSARY.md)

---

## 1. 프로젝트 개요 및 평가 기준 대응

웹에서 제출된 사용자 코드(**Python 3.11 / JavaScript Node.js 20**)를 호스트 EC2 서버와 분리된 **언어별 AWS Lambda MicroVM**에서 안전하게 실행·채점하고, 무상태 JWT 기반 Degraded Mode·DLQ 자가 치유·ICPC 스코어보드·표절 탐지를 제공하는 **17개 알짜 AWS 서비스** 기반 클라우드 네이티브 채점 플랫폼입니다.

| 평가 항목 (배점) | 핵심 구현 대응 |
| :--- | :--- |
| **사용한 서비스의 수 (25)** | **17개 핵심 AWS 서비스** (+ `CloudFormation` IaC) — 불필요/중복 서비스(`Bastion`, `ElastiCache`, `Glue+Athena`, `CloudTrail`, `Route 53`, `Step Functions`, `AWS Backup`)를 과감히 제거해 **100% 실제 역할·코드·콘솔 시연으로 증명 가능한 밀도** 확보 |
| **서비스의 적절성 (25)** | **정량적 용량·격벽 설계**: Lambda 동시성 **`4(Py)+4(JS)+2(예비)=10` Bulkhead**([ADR-0002](file:///Users/hun/Online_Code_Judge/docs/adr/0002-lambda-concurrency-bulkhead-in-learner-lab.md)), ASG `Min 2 → Max 6` 확장 시 `BoundedSemaphore(8)` DB 풀(`6×8=48 < RDS 66`) + 인메모리 `TTLCache`, **Judge → DynamoDB 직접 갱신**([ADR-0001](file:///Users/hun/Online_Code_Judge/docs/adr/0001-direct-judge-verdict-persistence.md)), WAF `48KB` Body 상한 + API GW Stage Throttling |
| **서비스의 완성도 (20)** | 멀티 언어 채점·커스텀 `Run`·대회 스코어보드·표절 탐지에 더해 **복합 장애 내결함성 완성**: 무상태 JWT + RDS 서킷 브레이커(**Degraded Mode** 중 문제 조회·실행·제출 무중단 + 복구 후 `rds_synced` 자동 반영), 2분 주기 **DLQ·좀비 `PENDING` Sweeper** + **DLQ 원클릭 Redrive**, 대기열 기반 **적응형 폴링(`1s→2s→4s`)**, 출제 `Verification Run` 분리(`VALIDATING → PUBLISHED \| QUARANTINED`) |
| **서비스 간 연계도 (20)** | **단절 없는 폐루프(Closed-Loop) 자가 치유**: `API GW → WAFv2 → ALB → EC2 ASG → SQS(+DLQ) → Py/JS Lambda → DynamoDB 직접 갱신 → EC2 rds_synced 지연 동기화`, `DLQ → EventBridge 2m Sweeper → SYSTEM_ERROR 종결 + SNS → Admin Redrive`, `SECURITY_BLOCKED → EventBridge → SOAR 60초 쿨다운 + SNS` |
| **시연 여부 (10)** | 원클릭 데모 로그인, WAF SQLi `403` + ALB 직접 `403`, Python/JS 채점 & `Run`, ICPC 스코어보드, 표절 탐지, 3회 SOAR `403` 차단·즉시 해제, 출제 `Verification Run` 격리, ALB 20회 Burst, CPU 부하 `2→6` Scale-Out, 공유 Rate Limit(`429`), **DLQ 독성 작업 주입·Redrive**, **RDS 장애 시뮬레이션(Degraded Mode)·지연 동기화**, CloudWatch Logs Insights 쿼리 |

---

## 2. AWS Academy Learner Lab 실측 제약 및 대응 명세

| Learner Lab 제약 항목 | 실제 대응 구현 |
| :--- | :--- |
| **`CloudFront` 차단 (`DENIED`)** | CloudFront 완전 제거 → **`API Gateway (HTTP API, HTTPS + Throttling)` → `AWS WAFv2` → `ALB`** 구성, 프론트엔드(`/`)는 `backend.zip`에 번들해 FastAPI가 동일 오리진으로 서빙(CORS 제거) |
| **IAM 사용자/일반 역할 생성 불가** | 템플릿 내 `AWS::IAM::*` 리소스 **0개**. 기존 **`LabRole`** 및 **`LabInstanceProfile`** 자동 탐지 주입 |
| **Lambda 동시 실행 최대 10개** | SQS `EventSourceMapping`에 `MaximumConcurrency: 4` × 2개 함수(Python + Node.js) = `8`개 + 실시간 `/api/run`·`SOAR/Sweeper`·`Verification Run` 예비 `2`개 = **총 10개 상한 정확 준수** |
| **RDS 제약** | 소문자 엔진명 `mysql`, `db.t3.micro`, `gp2`, `MultiAZ: false`, `PubliclyAccessible: false`, `MonitoringInterval: 0`, `BackupRetentionPeriod: 0`, 2-AZ `DbSubnetGroup` + `BoundedSemaphore(8)` 풀 + 인메모리 `TTLCache` 보호 |
| **EC2 수량 상한 (최대 9대, 32 vCPU)** | 퍼블릭 Bastion 제거(`SSM Session Manager` 전환) → Web API ASG(`Min 2 / Desired 2 / Max 6`) = **최대 6대**, 키페어 `vockey` |
| **장기 보존 & 예산 한도 관리** | `ENV=dev`(단일 NAT) 개발 모드 지원 + `scripts/teardown.sh` 원클릭 전체 삭제로 유휴 과금 차단 |

---

## 3. 컴포넌트별 실제 구현 상세

### 3.1 2-스택 CloudFormation IaC (`infra/`)
1. **[01-network.yaml](file:///Users/hun/Online_Code_Judge/infra/01-network.yaml)**:
   - `Environment` 파라미터(`prod`/`dev`)와 `IsProd` Condition으로 NAT GW 수(2개 vs 1개) 분기.
   - 3티어 6서브넷(Public/Private App/Isolated DB), 무료 S3/DynamoDB Gateway Endpoint, Zero-SSH Security Group 체이닝(`AlbSg → AppSg → DbSg`), DB NACL(`3306` + `1024-65535`), 버전관리 `AssetsBucket` 생성.
2. **[02-platform.yaml](file:///Users/hun/Online_Code_Judge/infra/02-platform.yaml)**:
   - **경계 보안 & 진입점**: `ApiGatewayHttpApi` (`HTTP_PROXY`, `overwrite:header.X-Origin-Verify`, Stage Throttling `200/100`) + `OnlineJudgeWebAcl` (`48KB` Body 상한/`KB_64` + Forwarded-IP Rate Limit + SQLi/Common + `/api/submit`·`/api/run` `ScopeDownStatement`) + `OnlineJudgeALB` (직접 접근 `403`, 드레이닝 `30s`).
   - **시크릿 & 설정 분리**: `OnlineJudgeSecrets`(`Secrets Manager`: `db-password`, `jwt-secret`, `origin-verify`) + `SSM Parameter Store`(`db-host` → `!GetAtt RDSInstance.Endpoint.Address`, `db-name`, `db-user`, `LatestAmiId`).
   - **비동기 큐 & 멀티 언어 Lambda**: `JudgeDeadLetterQueue`(14일 보존) ← `JudgePythonQueue` & `JudgeJsQueue`(`VisibilityTimeout: 90`, `maxReceiveCount: 2`) → `MaximumConcurrency: 4 + 4` → `JudgeLambdaFunction`(`python3.11`) / `JudgeJsLambdaFunction`(`nodejs20.x`).
   - **S3 Logs & DynamoDB**: `LogsBucket`(`submissions/` 30일 만료, `jobs/`·`results/` 1일 만료), `SubmissionsTable`(On-Demand, `24h TTL`, 공유 Rate Limit·SOAR Cooldown·Verification 결과 통합).
   - **EC2 ASG (`WebApiAutoScalingGroup`)**: AL2023 + 오프라인 Wheel 번들(`~40s` 고속 부팅) + `uvicorn --workers 2`, CPU Target Tracking(40%) + `LatencyStepScalingPolicy`(지연 >1.5s 시 `+2`대 증설), `Min 2 / Max 6`.
   - **관측성 & 자동 대응**: `CloudWatchDashboard`, `JudgeLogGroup` & `JudgeJsLogGroup`(7일 보존) + `MetricFilter` 8종 + **Logs Insights 저장 쿼리 3종** + `Alarm` 9종 → `AlertTopic`(SNS 이메일), `EventBridge` (`SOAR 3회 60초 자동 차단` + `2분 주기 DLQ/좀비 Sweeper`), `ProblemWorkflowLambdaFunction` (단일 Lambda 출제 검증).

### 3.2 테스트 및 검증 현황
- 전체 실행 명령: `python3 -m pytest -v` → **33 passed** ([test_sandbox.py](file:///Users/hun/Online_Code_Judge/tests/test_sandbox.py) 6개, [test_api.py](file:///Users/hun/Online_Code_Judge/tests/test_api.py) 12개, [test_s3_pipeline.py](file:///Users/hun/Online_Code_Judge/tests/test_s3_pipeline.py) 12개, [test_cloudformation.py](file:///Users/hun/Online_Code_Judge/tests/test_cloudformation.py) 3개).

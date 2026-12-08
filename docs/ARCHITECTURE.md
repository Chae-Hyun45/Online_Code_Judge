# 시스템 아키텍처 및 AWS 서비스 설계 근거

> **대상 환경**: AWS Academy Learner Lab (ALLv2, 장기 보존형) · [실측 환경 명세](file:///Users/hun/Online_Code_Judge/docs/SANDBOX_ENVIRONMENT.md)  
> **연계 서비스 수**: 총 **17개 핵심 AWS 서비스** (전부 실제 코드·AWS 콘솔·라이브 시연으로 1:1 증명 가능)

## 1. 전체 아키텍처 흐름도

```mermaid
flowchart TB
    User["User Browser (HTTPS)"] --> APIGW["Amazon API Gateway (HTTP API, Managed HTTPS + Throttling)"]
    APIGW -->|"/ & /api/* + X-Origin-Verify"| WAF["AWS WAFv2 (32KB Cap / IP Rate Limit / SQLi / Common)"]
    WAF --> ALB["Application Load Balancer (Direct Access -> 403)"]

    subgraph VPC["VPC (10.0.0.0/16) - 2 AZ x 3 Tiers (Zero SSH)"]
        subgraph Pub["Public Subnets (10.0.1.0/24, 10.0.2.0/24)"]
            ALB
            NAT["NAT Gateways (AZ1, AZ2)"]
        end
        subgraph App["Private App Subnets (10.0.10.0/24, 10.0.20.0/24)"]
            ASG["EC2 Auto Scaling Group (2~6 x t3.micro, 2 workers, Offline Wheels, Step Scaling)"]
        end
        subgraph DB["Private Isolated DB Subnets (10.0.50.0/24, 10.0.51.0/24)"]
            RDS["RDS MySQL 8.0 (db.t3.micro, Single-AZ, gp2, NACL 3306)"]
        end
        VPCE["VPC Gateway Endpoints (S3 & DynamoDB - Free)"]
    end

    ALB --> ASG
    ASG -->|"VPC Endpoint (Status Poll + Shared Rate Limit + Cooldown)"| DDB["DynamoDB (24h TTL)"]
    ASG -->|"SendMessage (python)"| SQSPY["SQS Python Queue"]
    ASG -->|"SendMessage (javascript)"| SQSJS["SQS JS Queue"]
    SQSPY -->|"Redrive (maxReceiveCount=2)"| DLQ["SQS Dead-Letter Queue"]
    SQSJS -->|"Redrive (maxReceiveCount=2)"| DLQ
    SQSPY -->|"EventSourceMapping (MaxConcurrency=4)"| Lambda["AWS Lambda (Python 3.11 Non-VPC Sandbox)"]
    SQSJS -->|"EventSourceMapping (MaxConcurrency=4)"| LambdaJS["AWS Lambda (Node.js 20 Non-VPC Sandbox)"]
    Lambda -->|"GetObject (explicit keys)"| S3Assets["S3 Assets Bucket (Versioned Testcases)"]
    LambdaJS -->|"GetObject (explicit keys)"| S3Assets
    Lambda -->|"Direct Verdict Update (rds_synced=false)"| DDB
    LambdaJS -->|"Direct Verdict Update (rds_synced=false)"| DDB
    Lambda -->|"PutObject (submissions/ 30d audit)"| S3Logs["S3 Logs Bucket"]
    LambdaJS -->|"PutObject (submissions/ 30d audit)"| S3Logs
    Lambda -->|"Structured JSON Logs"| CW["CloudWatch (Dashboard + MetricFilter + Logs Insights + Alarms)"]
    LambdaJS -->|"Structured JSON Logs"| CW
    DLQ -->|"ApproximateNumberOfMessagesVisible >= 1"| CW
    CW -->|"SecurityBlocked / Timeout / Error / Throttle / DLQ / Latency Alarm"| SNS["Amazon SNS (Email)"]
    ASG -->|"Bounded Pool (8) + Circuit Breaker (Degraded Mode)"| RDS
    ASG -->|"Encrypted Secrets"| SM["AWS Secrets Manager"]
    ASG -->|"RDS Endpoint + LatestAmiId + Session Manager"| SSM["AWS Systems Manager (SSM)"]
    ASG -->|"Problem Verification Run"| WF["Verification Lambda (Validate -> Judge -> Publish/Quarantine)"]
    Lambda -->|"SECURITY_BLOCKED Event"| EB["Amazon EventBridge"] --> SOAR["SOAR & 2m Sweeper Lambda (60s Cooldown + DLQ/Zombie Fix + SNS)"]
    DLQ -.->|"2m Schedule Sweep"| SOAR
```

---

## 2. 사용 서비스별 선정 근거 & Well-Architected 매핑 (**17개 핵심 서비스**)

| # | 카테고리 | AWS 서비스 | 역할 및 연계 | 존재 이유 (빼면 생기는 문제) |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Edge / HTTPS** | **Amazon API Gateway (HTTP API)** | 관리형 HTTPS 진입점 + Stage Throttling(`200/100`), `X-Origin-Verify` 주입 | Learner Lab `CloudFront` 차단 상황에서 HTTPS 종단 불가 |
| 2 | **웹 방화벽** | **AWS WAF (WAFv2)** | Regional WebACL(`48KB` Body 상한/`KB_64` + Forwarded-IP Rate Limit `1500/60s` + SQLi/Common, `/api/submit`·`/api/run` 제외) | SQLi/XSS/대용량 폭탄이 앱 서버에 직접 도달 |
| 3 | **로드밸런싱** | **Elastic Load Balancing (ALB)** | Multi-AZ 분산, `/api/health`, `X-Origin-Verify` 미일치 `403` 차단, `30s` 드레이닝 | 단일 EC2 SPOF + API GW 우회 직접 접근 차단 불가 |
| 4 | **네트워크** | **Amazon VPC** | 3티어 6서브넷 격리, Security Group 체이닝(Zero-SSH), DB NACL(`3306`) | DB·웹 서버 공용망 노출 |
| 5 | **네트워크** | **VPC Gateway Endpoint** | Private Subnet ↔ S3 / DynamoDB 무료 백본 통신 | S3/DynamoDB 트래픽이 NAT GW를 경유해 비용·지연 발생 |
| 6 | **컴퓨팅** | **Amazon EC2** | FastAPI API(`2 workers`) + 프론트엔드 서빙 서버 (`t3.micro`) | 웹 API 및 정적 콘솔 호스팅 불가 |
| 7 | **탄력성** | **Amazon EC2 Auto Scaling** | `Min 2 / Max 6`, Target Tracking(CPU 40%) + `Step Scaling(+2, >1.5s)` + Wheel 오프라인 부팅(`~40s`) | 트래픽 급증 시 서버 다운 |
| 8 | **메시징** | **Amazon SQS (+ DLQ)** | 언어별 비동기 큐(`python`/`javascript`) + `maxReceiveCount: 2` → DLQ 격리 + Redrive | 동시 제출 폭주 유실 + 장애 메시지 증발 |
| 9 | **서버리스** | **AWS Lambda (Py + JS + SOAR + Workflow)** | `4+4+2=10` 동시성 격벽, Non-VPC 3중 샌드박스, DynamoDB 직접 판정 갱신, 출제 검증 | 악성 사용자 코드가 호스트 EC2/RDS 오염 |
| 10 | **NoSQL** | **Amazon DynamoDB** | 실시간 판정(`rds_synced` 지연 동기화), 24h TTL, 공유 Rate Limit(`429`), SOAR Cooldown | 다중 EC2 간 상태·Rate Limit 불일치 |
| 11 | **RDBMS** | **Amazon RDS (MySQL)** | 회원·문제(`VALIDATING/PUBLISHED/QUARANTINED`)·이력·ICPC 스코어보드 + 서킷 브레이커 | ACID 트랜잭션 및 SQL 집계 불가 |
| 12 | **스토리지** | **Amazon S3** | 버전관리 테스트케이스/Wheel 아티팩트(`AssetsBucket`), 감사 JSON(`LogsBucket`, 30d 만료) | 테스트케이스·아티팩트 내구성 저장 불가 |
| 13 | **시크릿** | **AWS Secrets Manager** | DB 비밀번호·JWT 시크릿·Origin-Verify 암호화 저장 및 런타임 로드 | EC2 UserData에 시크릿 평문 노출 |
| 14 | **구성·접속** | **AWS Systems Manager (SSM)** | RDS 엔드포인트·설정(`Parameter Store`), `LatestAmiId`, `Session Manager`(Bastion 대체) | Bastion EC2 상시 과금 및 SSH 22번 포트 노출 |
| 15 | **이벤트** | **Amazon EventBridge** | `SECURITY_BLOCKED` → SOAR 3회 자동 60초 차단 + `2분` 주기 DLQ/좀비 `PENDING` Sweeper | 반복 공격 자동 격리 및 좀비 `PENDING` 복구 불가 |
| 16 | **모니터링** | **Amazon CloudWatch** | 대시보드 + Logs MetricFilter + **Logs Insights 저장 쿼리 3종** + 알람 9종 | 부하·오류·DLQ 적체·공격 관측 및 알람 트리거 불가 |
| 17 | **알림** | **Amazon SNS** | 보안 차단·타임아웃·Lambda 오류/Throttle·DLQ·Sweeper·5XX 발생 시 실시간 이메일 경보 | 운영자 실시간 장애·보안 이벤트 인지 불가 |

*(인프라 자동화 도구로 **AWS CloudFormation** 2-스택 IaC 및 `deploy.sh`/`teardown.sh` 사용)*

---

## 3. AWS Academy Learner Lab 제약 준수 체크리스트
- [x] CLI 실측 차단 서비스 **`Amazon CloudFront` 완전 제거** (`API Gateway HTTP API + AWS WAFv2 + ALB`로 대체)
- [x] 신규 IAM 사용자/일반 역할 생성 없음 (`AWS::IAM::*` 0개, 기존 `LabRole` & `LabInstanceProfile` 사용)
- [x] Lambda 동시 실행 한도(10개) 격벽 준수 (`JudgePythonSqsMapping: 4` + `JudgeJsSqsMapping: 4` + 실시간 예비 `2` = **10**)
- [x] RDS 소문자 엔진명(`mysql`), `db.t3.micro`, `gp2`, `MultiAZ: false`, `PubliclyAccessible: false`, `MonitoringInterval: 0`, 2-AZ `DBSubnetGroup` + `BoundedSemaphore(8)` 풀 보호
- [x] 퍼블릭 Bastion/SSH 제거(`SSM Session Manager` 전환) 및 EC2 최대 수량 `6대` (`Min 2 / Max 6` ≤ 9대 상한, 32 vCPU 미만), 키페어 `vockey`

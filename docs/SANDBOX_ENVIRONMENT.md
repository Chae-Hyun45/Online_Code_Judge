# AWS Academy Learner Lab — 실행 환경 명세 (실측 확정)

> **대상 환경**: **AWS Academy Learner Lab (ALLv2)** (`us-east-1`, `us-west-2` / 장기 보존형)  
> **실측 검증일**: 2026-12-03 (CloudShell CLI 권한 점검 완료, Account `615436525261`)  
> **용도**: 본 프로젝트의 CloudFormation IaC·백엔드·채점기 설계 시 **허용 서비스 및 상한선 기준 문서**

---

## 1. CLI 실측 권한 결과 (핵심 서비스)

| 서비스 | CLI 점검 결과 | 본 프로젝트 적용 |
| :--- | :---: | :--- |
| **Amazon CloudFront** | **DENIED** | 제거 → **`API Gateway (HTTP API, HTTPS)` + `AWS WAFv2` + `ALB`**로 대체 |
| **Amazon SQS** | **OK** | Python/JS 언어별 채점 큐 + DLQ + `EventSourceMapping(MaximumConcurrency: 4 + 4)` |
| **AWS Secrets Manager** | **OK** | DB 비밀번호·JWT 시크릿·Origin-Verify 암호화 저장 (앱 1순위 로드) |
| **AWS WAFv2 (REGIONAL)** | **OK** | `OnlineJudgeALB` 연결 (SQLi/Common Managed Rules + IP Rate Limit `1500/60s`) |
| **Amazon Athena** | **OK** | CLI 허용 확인 (최종 플랫폼은 CloudWatch Logs Insights 3종 쿼리로 경량 일원화) |
| **Amazon Route 53** | **OK** | Private Hosted Zone 허용 확인 (최종 플랫폼은 SSM Parameter Store 직접 참조로 단순화) |

---

## 2. 허용 서비스 및 공식 제한 사항 (Learner Lab README 기준)

| 카테고리 / 서비스 | 허용 범위 및 필수 제약 |
| :--- | :--- |
| **수명 / 예산** | **장기 보존(Long-lived)**: 세션 종료 시 EC2는 중지 후 다음 세션에 자동 재시작. 단 **RDS·NAT Gateway는 과금 지속**, **예산 초과 시 계정 영구 비활성화** → 작업 종료 시 `scripts/teardown.sh` 권장 |
| **허용 리전** | `us-east-1`, `us-west-2` 한정 (`us-east-1`에서만 기존 키페어 `vockey` 제공) |
| **AWS IAM** | 사용자/그룹/일반 역할 생성 불가(**service-linked role 생성만 허용**). 기존 **`LabRole`** 및 **`LabInstanceProfile`** 사용 (콘솔 사용자와 유사한 넓은 권한) |
| **Amazon EC2 / ASG / EBS** | - 유형: `nano`, `micro`, `small`, `medium`, `large` (온디맨드, AWS Marketplace AMI 불가)<br>- **동시 실행 상한**: 리전당 **최대 9대**, 총 **최대 32 vCPU** (**20대 이상 시도 시 계정 즉시 삭제**)<br>- EBS: 최대 **100GB**, `gp2`/`gp3`/`sc1`/`standard` (PIOPS 불가) |
| **AWS Lambda** | - `LabRole` 연결<br>- **최대 동시 실행 수: 10개** → SQS `EventSourceMapping` `MaximumConcurrency: 4` × 2개(Python + Node.js) + 실시간 `/api/run`·SOAR·검증 예비 `2`개 = **4+4+2=10 격벽** |
| **Amazon RDS** | - 엔진: Aurora, MySQL, PostgreSQL, MariaDB, Oracle, SQL Server (**CloudFormation에서는 소문자 `mysql` 필수**)<br>- 유형: `nano`, `micro`, `small`, `medium` (온디맨드)<br>- 스토리지: `gp2` 최대 100GB (PIOPS 불가)<br>- **향상된 모니터링 불가** (`MonitoringInterval: 0` 필수)<br>- 주의: 중지 후 7일 지나면 자동 재시작 |
| **AWS CloudTrail** | 생성 가능, 단 **CloudWatch Logs 연동 불가** (S3 로깅만 사용) |
| **Amazon S3 / S3 Glacier** | 허용 (`Glacier` Vault Lock만 불가; S3 Lifecycle Glacier 전환 허용) |
| **네트워킹 / 보안** | `VPC`, `ELB (ALB)`, `Route 53`(도메인 등록 불가), `API Gateway`, `WAFv2`, `ACM`, `KMS`, `Secrets Manager`, `SSM`, `GuardDuty`, `Inspector`, `Security Hub` |
| **데이터 / 메시징 / 분석** | `DynamoDB`, `SQS`, `SNS`, `EventBridge`, `Step Functions`, `Athena`, `Glue`, `ElastiCache`, `Kinesis`, `Redshift`, `EFS` |
| **컨테이너 / 운영** | `ECR`(LabRole 읽기 전용, 콘솔 쓰기 가능), `ECS`, `Fargate`, `EKS`, `CloudFormation`, `CloudWatch`, `CloudShell`, `AWS Backup`, `Config`, `Resource Groups & Tag Editor` |

---

## 3. 명시적 미지원 / 금지 서비스

- **CLI 실측 차단**: **`Amazon CloudFront`** (`AccessDenied`)
- **목록 미포함**: `Amazon Cognito`, `AWS X-Ray`, `AWS AppSync`, `AWS IAM` 사용자·커스텀 역할 생성

---

## 4. 환경 선택 기록 (Learner Lab vs Architecting 3 vs Cloud Developing 2.x)

- **최종 선택**: **AWS Academy Learner Lab (ALLv2)**
- **사유**:
  1. **장기 보존**: 발표 전날 배포·SNS 구독 확정·리허설 완료 후 발표 당일 안정적 시연 가능.
  2. **정석 AWS 서비스 17개 연계**: `API Gateway (HTTPS) + AWS WAFv2 + ALB`, `EC2 ASG + SSM Session Manager`, `SQS+DLQ + Lambda(4+4+2)`, `DynamoDB + RDS`, `Secrets Manager + EventBridge + CloudWatch + SNS`를 우회 없이 정식 구현 (`CloudFront` 미지원만 `API Gateway + WAFv2 + ALB`로 깔끔하게 대체).
  3. **예산 안전 장치**: `ENV=dev`(NAT 1대) 기본 배포 + `scripts/teardown.sh` 원클릭 삭제로 예산 소모 통제.

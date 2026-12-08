# AWS 격리 샌드박스 기반 온라인 코드 채점 시스템

**AWS Academy Learner Lab (ALLv2)** 환경에 맞춰 **실제 코드·AWS 콘솔·라이브 시연으로 100% 증명 가능한 17개 알짜 AWS 서비스**로 설계·구현한 **멀티 언어(Python 3.11 + Node.js 20) 실시간 코딩 테스트 & 자가 치유(Self-Healing) 격리 채점 플랫폼**입니다.

## 핵심 특징
- **다중 계층 경계 보안 & 유량 제어**: `API Gateway (HTTP API, Stage Throttling)`가 관리형 HTTPS 진입점과 `X-Origin-Verify` 헤더를 주입하며, 뒷단 `ALB`는 **`AWS WAFv2`**(`48KB` Body 상한 + Forwarded-IP Rate Limit + SQLi/Common Managed Rules, `/api/submit`·`/api/run` 오탐 방지 `ScopeDownStatement`)와 직접 접근 `403` 게이트로 보호됩니다. 퍼블릭 `Bastion`/SSH(22번) 없이 **`SSM Session Manager`** 로 일원화했습니다.
- **고속 Scale-Out (`Min 2 → Max 6`) & 서킷 브레이커**: 오프라인 Linux Wheel 번들로 부팅 시간을 `~40초`로 단축하고 CPU Target Tracking + 급등 대응 `Step Scaling(+2)`을 결합했습니다. 인메모리 `TTLCache`와 인스턴스당 DB 연결 상한(`BoundedSemaphore(8)`, `6×8=48 < RDS 66`)으로 RDS 연결 고갈을 막고, RDS 장애 시 **무상태 JWT + 서킷 브레이커(`Degraded Mode`)** 로 문제 열람·테스트 실행·채점 접수를 무중단 유지합니다.
- **Lambda `4+4+2` 동시성 격벽 & 자가 치유 채점 파이프라인**: Learner Lab 동시성 한도(`10`)를 `Python SQS(4) + JS SQS(4) + 실시간 예비(2)`로 격리해 제출 폭주 중에도 `/api/run`·`SOAR`·출제 검증이 멈추지 않습니다. Judge Lambda가 **`DynamoDB`에 판정을 직접 기록**(`rds_synced` 지연 동기화)하고, 2분 주기 **EventBridge Sweeper** 및 **DLQ 원클릭 Redrive**로 무한 `PENDING`을 원천 제거합니다.
- **출제 검증(`Verification Run`) & 관측성**: 관리자 문제 출제 시 `VALIDATING` 비공개 등록 후 **`Verification Run Lambda`** 통과 시에만 `PUBLISHED`로 전환합니다(실패 시 `QUARANTINED` 자동 격리). 시크릿은 `Secrets Manager`, Private Subnet ↔ S3/DynamoDB는 무료 `VPC Gateway Endpoint`, 실시간 분석·경보는 `CloudWatch (Dashboard + MetricFilters + Logs Insights + Alarms) → SNS Email`로 연계됩니다.

## 디렉터리 구조
- [infra/](file:///Users/hun/Online_Code_Judge/infra/01-network.yaml): 2-스택 CloudFormation (`01-network.yaml`, `02-platform.yaml`)
- [backend/](file:///Users/hun/Online_Code_Judge/backend/app.py): FastAPI 웹 API, 무상태 JWT, 2단 보호(`TTLCache` + `BoundedSemaphore`), 서킷 브레이커, SQS/DDB/RDS/Lambda 연동
- [judge/](file:///Users/hun/Online_Code_Judge/judge/handler.py): Python 3.11 Judge Lambda (`sandbox.py`), SOAR+5m Sweeper (`soar_handler.py`), 출제 검증 (`workflow_handler.py`)
- [judge_js/](file:///Users/hun/Online_Code_Judge/judge_js/handler.js): Node.js 20 Judge Lambda 및 VM+자식프로세스 3중 보안 샌드박스 (`sandbox.js`)
- [frontend/](file:///Users/hun/Online_Code_Judge/frontend/index.html): 단일 파일 IDE 콘솔 (Python/JS 전환, 적응형 폴링, 실시간 탄력성·DLQ·Degraded Mode 카오스 시연 패널)
- [testcases/](file:///Users/hun/Online_Code_Judge/testcases/P1/1.in): 8개 알고리즘 문제(P1~P8, 32개 TC) 입출력 테스트케이스
- [scripts/](file:///Users/hun/Online_Code_Judge/scripts/deploy.sh): AWS 원클릭 배포(`deploy.sh`) 및 예산 보호 정리(`teardown.sh`) 스크립트
- [docs/](file:///Users/hun/Online_Code_Judge/docs/ARCHITECTURE.md): [도메인 용어집](file:///Users/hun/Online_Code_Judge/GLOSSARY.md) · [ADR](file:///Users/hun/Online_Code_Judge/docs/adr/0001-direct-judge-verdict-persistence.md) · [아키텍처](file:///Users/hun/Online_Code_Judge/docs/ARCHITECTURE.md) · [구현 명세](file:///Users/hun/Online_Code_Judge/docs/SPEC_AND_IMPLEMENTATION.md) · [시연 런북](file:///Users/hun/Online_Code_Judge/docs/DEMO_RUNBOOK.md) · [Learner Lab 환경 명세](file:///Users/hun/Online_Code_Judge/docs/SANDBOX_ENVIRONMENT.md)

## 1. 로컬 미리보기 및 테스트
```bash
cd /Users/hun/Online_Code_Judge

# 전체 단위/통합/카오스 복원력/CFN 검증 테스트 실행 (33 passed)
python3 -m pytest -v

# 로컬 서버 실행 (SQLite + 인메모리 큐 + Python/Node.js 로컬 샌드박스)
LOCAL_MODE=1 python3 -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
# 브라우저에서 http://127.0.0.1:8000 접속
```

## 2. AWS Academy Learner Lab 원클릭 배포
AWS CloudShell(또는 랩 터미널)에 프로젝트 폴더를 올린 뒤 실행합니다.
```bash
# 기본 배포(단일 NAT 예산 절약 모드)
ALERT_EMAIL="your-email@example.com" bash scripts/deploy.sh
# 운영 Multi-AZ NAT(2대) 모드:
ENV=prod ALERT_EMAIL="your-email@example.com" bash scripts/deploy.sh
```
작업 종료 시 예산 보호를 위해 리소스 일괄 삭제:
```bash
bash scripts/teardown.sh
```

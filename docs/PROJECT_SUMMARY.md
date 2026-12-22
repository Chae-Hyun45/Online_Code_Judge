# Online Code Judge — 프로젝트 전체 정리 & 아카이브 가이드

> **저장소**: `https://github.com/Chae-Hyun45/Online_Code_Judge` (`PRIVATE`, 브랜치 `main`)  
> **주제**: AWS 격리 샌드박스 기반 온라인 코드 채점 시스템 (2026학년도 2학기 클라우드 컴퓨팅 기말 개인 프로젝트)  
> **최종 정리일**: 2026-12-22

---

## 1. 프로젝트 개요

- **목표**: 사용자가 제출한 임의의 코드(`Python`, `Node.js`)를 웹 서버(`EC2`)에서 물리적으로 분리해 안전하게 격리 실행하고, 장애·보안 이벤트 중에도 중단 없이 동작하는 클라우드 네이티브 채점 플랫폼 구축.
- **인프라 규모**: **17개 AWS 핵심 서비스 · 104개 리소스** (`CloudFormation` 2-스택 IaC: `infra/01-network.yaml`, `infra/02-platform.yaml`).
- **검증**: `pytest` 단위 테스트 **34/34 통과**, 실제 AWS Management Console + 배포 웹앱 + Gmail 수신함 시연 영상 4편 확보.

---

## 2. 핵심 아키텍처 & 구현 내역

### 2-1. 경계 보안 & 네트워크 (`p.4` ~ `p.10`)
- **API Gateway (HTTP API)**: `Learner Lab`의 `CloudFront` 제약을 대체해 HTTPS 진입점을 제공하고, 모든 요청에 `Secrets Manager`의 `X-Origin-Verify` 비밀 헤더 자동 주입.
- **AWS WAFv2**: `SQLiRuleSet`, `CommonRuleSet`, 분당 `1,500`회 Rate Limit 적용. 코드 구문 오탐 방지를 위해 `/api/submit`만 예외 처리하고 백엔드 파라미터 바인딩 + Lambda 샌드박스가 방어 전담.
- **VPC 3계층 (6 서브넷, `10.0.0.0/16`)**:
  - `Public` (`10.0.1.0/24`, `2.0/24`): `ALB`, `NAT Gateway`
  - `Private App` (`10.0.10.0/24`, `20.0/24`): `EC2` (외부 직접 인바운드 차단)
  - `Isolated DB` (`10.0.50.0/24`, `51.0/24`): `RDS MySQL 8.0` (인터넷 경로 없음 + `NACL TCP 3306` 2중 방어)
- **VPC Gateway Endpoints**: `S3`, `DynamoDB` 통신을 NAT 없이 내부 무료 전용 경로로 직결.
- **SSM Session Manager / Parameter Store**: `SSH 22` 포트 및 Bastion 없이 웹 터미널 접속 + 최신 AMI ID/설정 조회.

### 2-2. 다중 서버 분산 & 자동 확장 (`p.11` ~ `p.13`)
- **ALB (L7)**: `X-Origin-Verify` 없는 직접 접속 즉시 `403` 차단, 다중 가용영역(`us-east-1a`, `1b`) `EC2` 2대로 고르게 분산 (`Target Group 2/2 Healthy`).
- **Auto Scaling Group (`Min 2 / Max 6`)**: `CPU 40%` 초과 또는 응답 `1.5초` 지연 시 `+2대` 확장(`2 → 4 → 6`), 부하 해소 및 쿨다운 후 축소(`6 → 4 → 2`).
- **RDS 보호 산정**: `EC2` 1대당 DB 커넥션 풀을 `8개`로 제한해 최대 `6대` 가동 시에도 `6 × 8 = 48 < 66`으로 소형 RDS 연결 한도 보존.

### 2-3. 비동기 큐 · 격리 Lambda · DynamoDB (`p.14` ~ `p.19`)
- **SQS 언어별 큐 분리 + DLQ**: `backend/store.py`(`sqs.send_message`)로 `Python`/`JS` 큐 분리 전송 후 `202 Accepted` 즉시 반환. `maxReceiveCount: 2`로 2회 연속 실패 시 `DLQ` 격리(`14d` 보관) 및 `redrive_dlq`로 100% 재투입 복구 (`infra/02-platform.yaml`, `backend/app.py`).
- **Non-VPC Lambda (`4+4+2` 자원 분리)**: 계정 동시성 한도 `10`개를 `Python(4)` + `Node.js(4)` + 예비 `2`(`Run`/보안 `SOAR`/`Workflow`)로 배분.
  - **VPC 밖 배치 이유**: ① `ENI` 초기 구동 지연 제거, ② 악성 코드 침해 시 내부 RDS 망 접근 원천 차단.
- **언어별 샌드박스**: `Python` (`AST` 구문 검사 + `rlimit` 256MB/1MB + 독립 서브프로세스) / `Node.js` (위험 모듈 차단 + `vm` 격리 컨텍스트 + 타임아웃).
- **DynamoDB 멱등성 기록**: `ConditionExpression`으로 `PENDING` 상태일 때만 1회 갱신해 SQS 중복 전달 시 덮어쓰기 방지.

### 2-4. 장애 복원 · 보안 자동화 · 관측 & 운영 (`p.20` ~ `p.27`)
- **RDS 무중단 채점 (Circuit Breaker)**: DB 장애 감지 시 `25초` 차단기 작동 → `TTLCache` + `DynamoDB` 비상 모드(`Degraded Mode`)로 채점 유지 → 복구 시 `rds_synced=false` 이력 자동 동기화.
- **EventBridge + SOAR / Sweeper**: `SECURITY_BLOCKED` 3회 누적 시 `SOAR Lambda`가 4회차부터 `60초`간 `403` 자동 차단. `Sweeper`는 `2분` 주기로 `DLQ`/미처리 작업 감시 (`judge/soar_handler.py`).
- **Workflow Lambda**: 신규 출제 문제의 테스트케이스 자동 검증 통과 시에만 `PUBLISHED` 공개 (`Bulkhead 2` 슬롯).
- **CloudWatch → SNS → Gmail**: 통합 대시보드, `Logs Insights`(최근 30건 즉시 집계), 경보 `10개` 구성. 보안 차단 `1건` 이상 발생 시 `OK → ALARM` 전환 및 `SNS` 이메일 즉시 발송.
- **운영 · 시연 데이터**:
  - `backend/auth.py`, `backend/db.py`, `frontend/index.html`: 데모 계정 3종(`is_admin` 관리자 권한 분리) + 상단 사용자 전환 및 문제 탐색기.
  - `scripts/seed_demo_data.py`: 유저 5명, `AC`/`WA`/`TLE`/`SECURITY_BLOCKED`, `P1` 표절 쌍, `SOAR` 차단, `WAF` 차단 프로브 자동 적재.
  - `S3`: `Assets`(버전 관리) / `Logs & Audit`(임시 파일 `1일` · 감사 로그 `30일` 자동 만료).
  - 실시간 **ICPC 대회 스코어보드**(오답 `+20분` 패널티) 및 `AST` 기반 표절 탐지.

---

## 3. 주요 트러블슈팅 & 설계 의사결정

| 항목 | 문제 / 제약 | 해결 및 근거 |
| :--- | :--- | :--- |
| **Node.js Lambda 버그** | AWS Lambda가 3번째 인자로 `callback` 함수를 넘겨 `s3Client`와 충돌(`TypeError`) → `PENDING` 대기 및 `DLQ` 적재 | 타입 가드 추가 후 `DLQ Redrive`로 유실 0건 복구 확인 (`p.18`) |
| **WAF 정상 코드 오탐** | 학생 소스코드 내 따옴표·`SELECT` 키워드가 `SQLi` 규칙에 걸려 차단 | `/api/submit`만 WAF 예외 처리 + 백엔드 SQL 파라미터 바인딩 & Lambda 샌드박스로 이중 방어 (`p.10`) |
| **Learner Lab 제약 우회** | `CloudFront` 생성 제한, 신규 `IAM Role` 금지, `Lambda` 동시성 10개 한도, `SSH 22` 노출 부담 | `API GW + WAFv2`, `LabRole` 단일 재사용, `4+4+2` 동시성 분리, `SSM Session Manager` 채택 (`p.4`) |
| **단일 NAT / Single-AZ** | 개발환경(`dev`) 과금 및 인스턴스 상한 부담 | `IsProd` 조건 분기로 `dev`는 단일 NAT 절감, `prod` 전환 시 NAT 2개 + RDS Multi-AZ 즉시 이중화 (`p.8`, `p.27`) |
| **Step Functions / Cognito 미사용** | 오케스트레이션·외부 인증 풀 도입 여부 | 단단계 검수라 `SQS + 단일 Lambda`가 단순·저비용; 인증은 재배포 일관성 위해 `bcrypt + JWT` 구현(상용 시 `Cognito` 확장) |

---

## 4. 최종 산출물 & 정리 내역

### 4-1. 발표자료 & 실증 영상
- [Online_Code_Judge_발표자료.pdf](../Online_Code_Judge_발표자료.pdf) — 제출용 슬라이드 PDF (25장)
- [Online_Code_Judge_발표용.html](../Online_Code_Judge_발표용.html) — 영상 4편 삽입 인터랙티브 발표 슬라이드 (29장, `00_full_demo.mp4` 정지화면 모달 제거 완료)
- [Online_Code_Judge_전체시연영상.mp4](../Online_Code_Judge_전체시연영상.mp4) — `part1`~`part4` 무손실 병합본 (`121.43초`, 한글 배너·강조박스·Gmail 마스킹 유지)
- `docs/videos/part1_architecture_iac.mp4` ~ `part4_resilience_soar_gmail.mp4` — 최종 편집본 4편

### 4-2. 발표 대본 & Q&A 대비 (`docs/presentation/`)
- [PRESENTATION_SCRIPT_12MIN.md](presentation/PRESENTATION_SCRIPT_12MIN.md) — 10분 컷(`발표+영상 7분` + `질문·시연 3분`) 압축 실전 대본
- [PRESENTATION_QNA_40.md](presentation/PRESENTATION_QNA_40.md) — 평가기준 연동 심화 Q&A 40선
- [다이어그램_질문대비.txt](presentation/다이어그램_질문대비.txt) — `p.5` 다이어그램 기준 예상 질문 10선 · 대안 비교 8선 · 위치별 아이콘 18개 · 세부 숫자/라벨 8선
- [발표자_대본.html](presentation/발표자_대본.html) — 모바일 최적화 오프라인 프롬프터 (`대본` · `다이어그램(★핵심 목차 + 20개 원터치 버튼)` · `Q&A 40` · `약어` 탭, 타이머·스와이프·Wake Lock)
- [PRESENTATION_SCRIPT.md](presentation/PRESENTATION_SCRIPT.md) / [VIDEO_STORYBOARD.md](presentation/VIDEO_STORYBOARD.md)

### 4-3. CI/CD & 최종 정리
- `.github/workflows/deploy.yml`: 발표자료(`Online_Code_Judge_발표용.html` + `docs/videos/part1~4.mp4`) **GitHub Pages** 배포 워크플로 구성. 현재 저장소는 `PRIVATE` 유지(추후 포트폴리오 공개 시 `Public` 전환 + `Settings → Pages → Source: GitHub Actions` 활성화).
- 임시·구버전 파일 약 `63MB` 삭제 완료 (`build/`, `*.zip`, 수업 공지 PDF, `docs/videos/raw/`, 구버전 `01~04_*.mp4`).
- 로컬 전용 중요 파일 `0건` 검증 완료 (캐시 파일 제외 모든 산출물 `origin/main`에 보관).

---

## 5. 주요 커밋 이력 (`main`)

- `aad2318` `chore: organize presentation notes into docs/presentation`
- `9820ea2` `docs: update 12-minute presentation script`
- `1648c79` `update 12-minute presentation script documentation`
- `faf33f2` `docs: add presentation QnA document and update 12-minute script`
- `407ab6b` `ci: deploy presentation deck to GitHub Pages`
- `c8c65de` `ci: fix pytest pythonpath and skip push deploy when AWS secrets unset`
- `0c96373` `ci: add GitHub Actions workflow for testing and AWS deployment`
- `8cc7db4` `docs: rewrite README with architecture, features, API, and setup guide`
- `754acda` `Initial commit: Online Code Judge platform`

---

## 6. 복원 & 재배포 명령 (필요 시)

```bash
# 저장소 복원
git clone https://github.com/Chae-Hyun45/Online_Code_Judge.git
cd Online_Code_Judge

# 테스트 실행
python3 -m pytest -v

# AWS 배포 / 삭제 (Learner Lab 세션 활성화 후)
bash scripts/deploy.sh
bash scripts/teardown.sh

# 데모 백 데이터 적재
python3 scripts/seed_demo_data.py https://<api-id>.execute-api.us-east-1.amazonaws.com
```

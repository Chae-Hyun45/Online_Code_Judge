# 프로젝트 개발 및 대화 히스토리 (`Online_Code_Judge`)

작성일: 2026-12-22
작성자: 김채현 (`22160014`)
개인 백업 리포지토리: `https://github.com/Chae-Hyun45/Online_Code_Judge` (Private)

---

## 1. 프로젝트 개요

사용자 제출 코드(`Python`, `Node.js`)를 웹 서버(`EC2`)에서 물리적으로 분리해 **VPC 밖 1회용 `Lambda` 샌드박스**에서 격리 실행하고, 장애·보안 위협 중에도 중단 없이 동작하도록 설계한 **AWS 클라우드 네이티브 온라인 코드 채점 시스템**입니다.

- **백엔드 / 프론트엔드**: `FastAPI` (`backend/`), 단일 HTML (`frontend/index.html`), `bcrypt + JWT` 인증(데모 계정 3종 `is_admin` 권한 분리), 단위 테스트 `pytest 34/34` 통과
- **인프라 / 보안**: `AWS CloudFormation` 2-스택 IaC (`17개` 서비스 · `104개` 리소스), `API Gateway(HTTP API)` HTTPS + `X-Origin-Verify` `403`, `WAFv2` (`SQLi`/`CommonRule`/분당 `1,500`회 + `/api/submit` 예외), `VPC` 3계층(6서브넷, `NACL 3306`, 무료 `S3`/`DynamoDB Gateway Endpoint`), `SSM Session Manager`(SSH 22 제거), `Secrets Manager`
- **비동기 채점 / 데이터**: `ALB` 다중 가용영역(`1a`·`1b`) 분산 + `ASG(Min 2 / Max 6, 6×8=48 < RDS 66)`, 언어별 `SQS` + `DLQ(maxReceiveCount=2, 14d)`, `Non-VPC Lambda(4+4+2)`, `Python` 3중 격리(`AST` + `rlimit` + 서브프로세스) / `Node.js` `vm` 격리, `DynamoDB`(`ConditionExpression` 멱등성 · 공유 `429` · `SOAR` TTL) + `RDS MySQL 8.0`(`25초` Circuit Breaker + `TTLCache` 무중단 채점 및 자동 동기화)
- **관측 / 자동화 / CI·CD**: `EventBridge` + `SOAR`(3회 위반 60초 `403`) + 2분 `Sweeper`, `Workflow Lambda`(출제 검증), `CloudWatch`(대시보드 · 경보 10개 · `Logs Insights`) → `SNS` → Gmail, `GitHub Actions` Pages 배포 워크플로(`.github/workflows/deploy.yml`)

---

## 2. 개발 타임라인 및 주요 의사결정

### 2026-12-02 ~ 12-03 — 기획·샌드박스·ADR 수립
- AWS Academy Learner Lab 샌드박스 환경 제약 분석 및 FastAPI/프론트엔드/테스트/IaC 기본 뼈대 구축.
- `Python` 3중 샌드박스(`judge/sandbox.py`), `Node.js` 격리(`judge_js/`), 문제 시드(`backend/problems_seed.py`), `AST` 표절 탐지(`backend/plagiarism.py`) 구현.
- 도메인 용어집([`GLOSSARY.md`](../GLOSSARY.md)) 및 아키텍처 결정 기록([`0001-direct-judge-verdict-persistence.md`](./adr/0001-direct-judge-verdict-persistence.md), [`0002-lambda-concurrency-bulkhead-in-learner-lab.md`](./adr/0002-lambda-concurrency-bulkhead-in-learner-lab.md)) 작성.

### 2026-12-04 ~ 12-06 — AWS 2-스택 IaC·장애 복원·SOAR 자동화 완성
- 네트워크 스택(`infra/01-network.yaml`: 3계층 VPC 6서브넷, `NAT`, 무료 `Gateway Endpoint`, `DB NACL 3306`) 및 플랫폼 스택(`infra/02-platform.yaml`: 104개 리소스) 완성.
- RDS 장애 우회 캐시(`backend/cache.py`), SQS/DynamoDB/DLQ `Redrive` 저장소(`backend/store.py`), 채점·출제 검증·SOAR/Sweeper Lambda(`judge/handler.py`, `workflow_handler.py`, `soar_handler.py`) 완성.
- 문서 및 아키텍처 다이어그램([`ARCHITECTURE.md`](./ARCHITECTURE.md), [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md), [`SANDBOX_ENVIRONMENT.md`](./SANDBOX_ENVIRONMENT.md), [`SPEC_AND_IMPLEMENTATION.md`](./SPEC_AND_IMPLEMENTATION.md), `architecture.drawio`/`.png`/`.svg`) 작성.

### 2026-12-08 ~ 12-09 — 첫 백업·교수님 피드백 반영·실증 녹화
- GitHub 초기 커밋 및 `README.md` 전면 개편 (`754acda`, `8cc7db4`).
- 교수님 요구사항(구조 중심·백 데이터 사전 적재·실제 Management Console·영상 시연 가능·질의응답 필수) 반영:
  - 멀티 데모 계정 3종 및 `is_admin` 권한 분리 (`backend/auth.py`, `backend/db.py`, `backend/app.py`, `frontend/index.html`).
  - 백 데이터 자동 적재 스크립트 추가 (`scripts/seed_demo_data.py`), `pytest 34/34` 통과.
  - 실제 AWS 콘솔·배포 웹앱·Gmail 수신함 영상 녹화 완료.

### 2026-12-10 ~ 12-12 — 인터랙티브 발표자료 & 실증 영상 4편 편집
- 코드·테스트·발표 문서 푸시 및 `.gitignore` 정비 (`48ccc5e`, `09205a7`, `c2ce3ad`).
- 29장 인터랙티브 HTML 발표자료([`Online_Code_Judge_발표용.html`](../Online_Code_Judge_발표용.html)) 제작.
- `docs/videos/part1~4.mp4` 로딩 컷, 한글 설명 배너, 빨간 강조 박스, Gmail 개인메일 마스킹 편집 (`24.0s` / `28.6s` / `28.3s` / `40.6s`).

### 2026-12-14 — 요약 영상 검증 & GitHub Actions 구축
- Chrome 직접 검증으로 `00_full_demo.mp4` 정지화면 결함(`av1` 재인코딩 후에도 34초 내내 동일 화면) 발견 → 모달·버튼·파일 삭제 (`5b9dfd0`).
- GitHub Actions 워크플로 구축(`0c96373`), `python -m pytest -v` 및 AWS Secret 미등록 시 스킵 가드 수정(`c8c65de`, Run `49216188762` 통과).
- 발표자료만 GitHub Pages로 배포하는 워크플로로 전환(`407ab6b`). 저장소 `PRIVATE` 유지 결정.

### 2026-12-16 — 기말 발표 당일 최적화 & Q&A 집중 대비
- 대본(`671`줄)을 [`PRESENTATION_SCRIPT_12MIN.md`](./presentation/PRESENTATION_SCRIPT_12MIN.md)와 [`PRESENTATION_QNA_40.md`](./presentation/PRESENTATION_QNA_40.md)로 분리 (`faf33f2`).
- 모바일 최적화 발표자 프롬프터([`발표자_대본.html`](./presentation/발표자_대본.html)) 4단계 개편 및 `★ 핵심 예상 목차(9개)` + 4구역 20개 원터치 버튼 패드 추가 (`1648c79`, `9820ea2`).
- 10분 총량 맞춤(`발표+영상 7분` + `질문·시연 3분`) 대본 압축 및 용어 통일(`웹 방화벽(WAF)`, `ALB 로드밸런서`, `SOAR 보안 자동 대응`, `SNS` 유지, `VPC` 축약 유지).
- `part1~4` 무손실 병합(`-c copy`, 자막·강조박스·마스킹 유지) → [`Online_Code_Judge_전체시연영상.mp4`](../Online_Code_Judge_전체시연영상.mp4) (`121.43초`, `3.8MB`).
- `p.5` 다이어그램 기준 교수님 질문 대비([`다이어그램_질문대비.txt`](./presentation/다이어그램_질문대비.txt): 핵심 10선 · 대안 비교 8선 · 위치별 아이콘 18개 · 세부 숫자/라벨 8선) 작성.

### 2026-12-17 ~ 12-22 — 시험 종료 후 정리 & 아카이브
- 임시·구버전·원본 녹화 파일 약 `63MB` 삭제 (`build/`, `*.zip`, 수업 공지 PDF, `docs/videos/raw/`, `01~04_*.mp4`).
- 발표 대본·메모 6개를 `docs/presentation/`로 이동 (`aad2318`).
- 로컬 전용 중요 파일 `0건` 검증(`PRIVATE` 유지), [`PROJECT_SUMMARY.md`](./PROJECT_SUMMARY.md)(`41d45bc`) 및 [`DEVELOPMENT_LOG.md`](./DEVELOPMENT_LOG.md)(`b6b5441`) 작성·백업 완료.

---

## 3. 정리된 대화 목록 (`Online_Code_Judge`, 총 8건)

1. `문서 및 발표` (`2026-12-22`) — 발표자료·영상·대본·모바일 프롬프터 개선, GitHub Actions/Pages, 다이어그램 Q&A 대비, 최종 정리·문서화
2. `프로젝트 구조 분석 및 발전 방안` (`2026-12-16`) — 프로젝트 구조 검토 및 개선 방향 정리
3. `깃 업로드` (`2026-12-10`) — 코드·문서 GitHub 업로드 및 `.gitignore` 정비
4. `실습환경 구성` (`2026-12-09`) — AWS Learner Lab 배포·실습 환경 세팅
5. `코드 수정` (`2026-12-09`) — 백엔드·프론트엔드 기능 보완 및 버그 수정
6. `프로젝트 압축` (`2026-12-09`) — 제출·배포용 압축 패키징
7. `로컬 테스트` (`2026-12-09`) — `LOCAL_MODE=1` 및 `pytest` 검증
8. `AWS Academy Cloud Architecting 샌드박스 랩 가이드` (`2026-12-02`) — 초기 샌드박스 환경 가이드 및 설계 착수

---

## 4. 최종 산출물 체크리스트

- [x] 프로젝트 README: [`README.md`](../README.md)
- [x] 아키텍처 문서 & 다이어그램: [`docs/ARCHITECTURE.md`](./ARCHITECTURE.md), `docs/architecture.drawio` / `.png` / `.svg`
- [x] ADR(아키텍처 결정 기록): [`docs/adr/0001-direct-judge-verdict-persistence.md`](./adr/0001-direct-judge-verdict-persistence.md), [`docs/adr/0002-lambda-concurrency-bulkhead-in-learner-lab.md`](./adr/0002-lambda-concurrency-bulkhead-in-learner-lab.md)
- [x] 운영·시연 런북 & 명세: [`docs/DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md), [`docs/SANDBOX_ENVIRONMENT.md`](./SANDBOX_ENVIRONMENT.md), [`docs/SPEC_AND_IMPLEMENTATION.md`](./SPEC_AND_IMPLEMENTATION.md)
- [x] 프로젝트 전체 정리 & 일자별 개발 기록: [`docs/PROJECT_SUMMARY.md`](./PROJECT_SUMMARY.md), [`docs/DEVELOPMENT_LOG.md`](./DEVELOPMENT_LOG.md)
- [x] 프로젝트 개발·대화 히스토리: [`docs/PROJECT_HISTORY.md`](./PROJECT_HISTORY.md)
- [x] 최종 발표자료 & 실증 영상: [`Online_Code_Judge_발표자료.pdf`](../Online_Code_Judge_발표자료.pdf), [`Online_Code_Judge_발표용.html`](../Online_Code_Judge_발표용.html), [`Online_Code_Judge_전체시연영상.mp4`](../Online_Code_Judge_전체시연영상.mp4), `docs/videos/part1~4.mp4`
- [x] 발표 대본 & Q&A 대비: [`docs/presentation/PRESENTATION_SCRIPT_12MIN.md`](./presentation/PRESENTATION_SCRIPT_12MIN.md), [`docs/presentation/PRESENTATION_QNA_40.md`](./presentation/PRESENTATION_QNA_40.md), [`docs/presentation/다이어그램_질문대비.txt`](./presentation/다이어그램_질문대비.txt), [`docs/presentation/발표자_대본.html`](./presentation/발표자_대본.html)
- [x] IaC & 자동화 스크립트: `infra/01-network.yaml`, `infra/02-platform.yaml`, `scripts/deploy.sh`, `scripts/teardown.sh`, `scripts/seed_demo_data.py`, `.github/workflows/deploy.yml`

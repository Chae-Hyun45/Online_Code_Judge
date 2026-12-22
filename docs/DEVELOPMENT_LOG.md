# Online Code Judge — 일자별 개발·대화 진행 기록

> **연관 문서**: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) · [README.md](../README.md) · [ARCHITECTURE.md](ARCHITECTURE.md)  
> **기간**: `2026-12-02` ~ `2026-12-22` (총 21일)

---

## 1. 구현 의도 & 설계 원칙

처음부터 **"단순히 코드 채점 웹 앱을 만드는 것"**이 아니라, **클라우드 아키텍처 관점에서 안전한 격리·분산·복원·관측 구조를 직접 설계하고 실제 AWS 콘솔로 증명하는 것**을 목표로 잡았습니다.

1. **실행 계층의 물리적 분리**: 사용자가 올린 임의 코드(`os.system`, 무한루프 등)가 웹 서버(`EC2`) 안에서 실행되지 않도록 `SQS` 뒤의 `Non-VPC Lambda`로 완전 분리.
2. **AWS Academy Learner Lab 제약 극복**: `CloudFront` 제한, 신규 `IAM Role` 금지, `Lambda` 동시 실행 `10개` 한도, `SSH 22` 노출 부담, 소형 `RDS(66연결)` 제약을 대체 서비스 조합(`API Gateway + WAFv2`, `LabRole` 단일 재사용, `4+4+2` 동시성 분리, `SSM Session Manager`, `EC2당 풀 8개`)으로 해결.
3. **현실 시나리오 기반 설계**: 실제 코딩테스트·알고리즘 대회(`ICPC`)에서 마감 직전 발생하는 **동시 제출 폭주(`ASG`·`SQS`)**와 **부정행위(`AST` 표절 탐지·3중 샌드박스·`SOAR` 자동 차단)**, 그리고 **DB 장애(`25초` Circuit Breaker + `DynamoDB` 우회)**를 모두 대비.
4. **코드형 인프라(IaC) 재현성**: 실습실 세션이 만료되어도 `scripts/deploy.sh` 한 줄로 `17개` 서비스·`104개` 리소스를 동일하게 재배포하고, `scripts/teardown.sh`로 깔끔하게 삭제 가능하게 구성.

---

## 2. 일자별 구현 & 대화 진행 기록

### `2026-12-02` — 프로젝트 뼈대 & 기본 환경 구성
- FastAPI 백엔드(`backend/`), 단일 HTML 프론트엔드(`frontend/index.html`), 채점기 요구사항(`judge/requirements.txt`), 테스트(`tests/`), CloudFormation 템플릿(`infra/`) 기본 디렉토리 구조 생성.

### `2026-12-03` — 3중 샌드박스 · 표절 탐지 · 아키텍처 결정 기록(ADR)
- **채점 샌드박스 & 문제 시드**: Python 3중 샌드박스(`judge/sandbox.py`: `AST` + `rlimit` + 독립 서브프로세스), Node.js 격리(`judge_js/`), 문제 시드(`backend/problems_seed.py`), `AST` 기반 표절 탐지(`backend/plagiarism.py`) 구현.
- **설계 문서화**: 도메인 용어집(`GLOSSARY.md`) 및 핵심 의사결정 기록 작성.
  - `ADR-0001`: Lambda가 EC2를 거치지 않고 `DynamoDB`에 채점 결과를 직접 기록 (`docs/adr/0001-direct-judge-verdict-persistence.md`).
  - `ADR-0002`: Learner Lab 동시성 한도 `10` 내에서의 `4+4+2` 자원 분리 (`docs/adr/0002-lambda-concurrency-bulkhead-in-learner-lab.md`).

### `2026-12-04` — 네트워크 격리 · 장애 우회 캐시 · 비동기 핸들러
- **네트워크 스택 (`infra/01-network.yaml`)**: `Public` / `Private App` / `Isolated DB` 3계층 VPC(6개 서브넷, `10.0.0.0/16`), `NAT Gateway`, 무료 `S3`/`DynamoDB Gateway Endpoint`, `DB NACL(3306)` 정의.
- **장애 복원 & 워크플로우**: RDS 장애 우회용 메모리 캐시(`backend/cache.py`), 채점 Lambda 핸들러(`judge/handler.py`), 출제 자동 검증 Lambda(`judge/workflow_handler.py`) 구현.

### `2026-12-06` — 플랫폼 스택 · 보안 자동화 · 아키텍처 다이어그램 완성
- **플랫폼 스택 (`infra/02-platform.yaml`)**: `API Gateway`, `WAFv2`, `ALB`, `EC2 ASG(2~6대)`, `SQS/DLQ`, `Lambda 4종`, `RDS`, `DynamoDB`, `EventBridge`, `CloudWatch`, `SNS`, `Secrets Manager` 등 104개 리소스 코드화.
- **백엔드·보안 자동화**: `backend/store.py`(SQS 전송·DynamoDB 멱등성·DLQ `Redrive`), `judge/soar_handler.py`(3회 위반 60초 `403` 차단 + 2분 주기 `Sweeper`) 완성.
- **문서·다이어그램**: `docs/ARCHITECTURE.md`, `DEMO_RUNBOOK.md`, `SANDBOX_ENVIRONMENT.md`, `SPEC_AND_IMPLEMENTATION.md`, `architecture.drawio`/`.png`/`.svg` 작성.

### `2026-12-08` — GitHub 첫 푸시 & 발표자료 방향성 정리
- **커밋**: `754acda` (`Initial commit`), `8cc7db4` (`README.md` 전면 개편).
- **대화 & 결정**:
  - 발표자료를 과한 "쉬운 비유"로 새로 복사하는 대신 **원래 자료의 가독성·구조를 높이는 방향**으로 확정.
  - 슬라이드에서 발표자만 봐야 할 메모·체크리스트 및 재배포마다 바뀌는 고정 배포 링크 제거 결정.

### `2026-12-09` — 교수님 요구사항 반영 (백 데이터 · 관리 콘솔 · 권한 분리)
- **교수님 피드백 반영**: "어플리케이션보다 **프로젝트 구조**, **백 데이터 사전 적재**, **실제 Management Console 화면**, **영상 시연 가능**, **질의응답 필수**".
- **구현 보강**:
  - 멀티 데모 계정 3종 및 `is_admin` 관리자 권한 분리 (`backend/auth.py`, `backend/db.py`, `backend/app.py`, `frontend/index.html`).
  - 백 데이터 사전 적재 스크립트 추가 (`scripts/seed_demo_data.py`).
  - 전체 `pytest` **34/34 통과**.
- **실증 녹화**: 실제 AWS 콘솔 + 배포 웹앱 + Gmail 수신함 영상 촬영 완료.

### `2026-12-10` ~ `2026-12-12` — 인터랙티브 HTML 발표자료 & 영상 4편 정교화
- **커밋**: `48ccc5e`, `09205a7`, `c2ce3ad`.
- **발표 슬라이드**: `Online_Code_Judge_발표용.html`(총 29장 = 본 슬라이드 25장 + STEP 1~4 영상 4장) 제작 및 페이지 번호 통일.
- **영상 4편 편집 (`docs/videos/part1~4.mp4`)**: 로딩 구간 컷, 한글 설명 배너, 빨간 강조 박스, Gmail 개인 메일 마스킹 적용 (`part1` `24.0s`, `part2` `28.6s`, `part3` `28.3s`, `part4` `40.6s`).
- **대본 정교화 대화**:
  - 부정적 표현 제거, 약어는 멘트 아래 별도 정리.
  - `라운드 로빈 50:50` → **"고르게 분산"**, `칸막이/Bulkhead` → **"자원 분리"**, `다국어` → **"멀티 언어/Python·Node.js"**로 표현 수정.
  - `p.7`, `p.14`, `p.16~18`(멱등성 강조), `p.20~21`(DLQ 2회 실패 의미), `p.27~28`(표절 의미) 보충.
  - 교수님 평가기준(`서비스 수 25 · 적절성 25 · 완성도 20 · 연계도 20 · 시연 10`) 기반 예상 Q&A 40선 재구성.

### `2026-12-14` — 통합 요약 영상 검증 & GitHub Actions 구축
- **커밋**: `5b9dfd0`, `0c96373`, `c8c65de`, `407ab6b`.
- **브라우저 직접 검증**: Chrome에서 `Online_Code_Judge_발표용.html`의 `G`(33초 요약 영상 `00_full_demo.mp4`) 재생을 직접 확인 → `av1` 코덱 재인코딩 후에도 **34초 내내 CloudFormation 1장 정지화면**임을 발견해 버튼·모달·파일 완전 삭제.
- **CI/CD 워크플로**:
  - `.github/workflows/deploy.yml` 작성 → 첫 실행 `ModuleNotFoundError: No module named 'backend'` 실패 확인 후 `python -m pytest -v` 및 AWS Secret 미등록 시 스킵 가드 수정(`c8c65de`, Run `49216188762` 통과).
  - 실제 AWS 배포 대신 **발표자료만 GitHub Pages로 배포**하는 워크플로로 전환(`407ab6b`). 저장소가 `PRIVATE`라 `Setup Pages`에서 `Resource not accessible by integration` 확인 후, 발표용은 `PRIVATE` 유지하기로 결정.
- LMS 제출용 압축파일 재생성.

### `2026-12-16` — 발표 당일 집중 개선 (프롬프터 · 10분 대본 · 풀영상 · 다이어그램 Q&A)
- **커밋**: `faf33f2`, `1648c79`, `9820ea2`.
- **대본 문서 분리**: 한 파일(671줄)로 섞여 보기 어려웠던 대본을 [PRESENTATION_SCRIPT_12MIN.md](presentation/PRESENTATION_SCRIPT_12MIN.md) + [PRESENTATION_QNA_40.md](presentation/PRESENTATION_QNA_40.md)로 분리하고, 삭제된 `00_full_demo.mp4` 언급 제거 및 영상 길이 최신화.
- **발표자 전용 프롬프터 (`docs/presentation/발표자_대본.html`) 4단계 반복 개선**:
  1. 최초 3탭(대본·Q&A·약어) 다크 네온 UI 제작.
  2. "색이 너무 많고 난잡하다" 피드백 → 종이 스타일 모노크롬 개편.
  3. "너무 텍스트와 다를 바 없다" 피드백 → **2톤(네이비+웜 하이라이트)** + 좌측 목차 사이드바 + 번호형 호흡 카드 + 영상 타임라인으로 개선.
  4. "휴대폰으로 보고 발표할 것" 요청 → **하단 엄지 고정 바 · 좌우 스와이프 · 목차 바텀 시트 · Wake Lock(화면 켜짐 유지) · 가로 스크롤 필터** 모바일 UX 적용.
- **대본 승인 기반 수정 & 10분 압축**:
  - `p.2` 슬라이드 제목 통일, `p.3` 직접 실행 위험 3가지, `p.4` `SSM Session Manager`, `p.5` 다이어그램 위치 포인터, `p.6/13/19/28` 짧은 1문장 보이스오버, `p.7` `다중 가용영역`/`50:50` 제거, `p.17` `Python`/`Node.js` 버전 제거 + **VPC 밖 배치 이유**, `p.24` 현실 시나리오(ICPC) 인과관계 교정, `p.27` `104개 리소스`·`Secrets Manager`·구체적 결과, 사족 제거, 용어 통일(`웹 방화벽(WAF)`, `ALB 로드밸런서`, `SOAR 보안 자동 대응`, `SNS` 유지, `VPC` 축약 유지).
  - 발표 시간이 줄어 **`발표+영상 7분` + `질문·시연 3분`** 총 10분 컷으로 압축 (`p.5/7/8/9/10/14/16/20/21/23/25/26/27` 핵심 보충).
- **통합 시연 영상 생성**: `part1`~`part4`가 동일 스펙(`h264`, `1920x924`, `30fps`)임을 확인해 `-c copy` **무손실 병합**으로 한글 자막·강조박스·Gmail 마스킹을 100% 유지한 `Online_Code_Judge_전체시연영상.mp4`(`121.43초`) 생성 및 제출 zip 포함.
- **교수님 실시간 질문 패턴 대비 (`docs/presentation/다이어그램_질문대비.txt`)**:
  - 다른 발표자 질문(`SSM`, `CloudWatch`, `ASG 최소/최대`, `SNS`, `SQS/DLQ 실제 코드`, `워커 Public 여부`, `Step Functions`, `Cognito`, `대안 비교`) 반영.
  - `p.5` 다이어그램의 세부 숫자/라벨/화살표(`EC2 #1/#2`, `NACL 3306`, `Isolated DB subnet 2`, `Age 60s / 14d / retry 2`, `Bulkhead 2`, `S3 1d/30d`, `IAM/암호화`) 및 **초기 빈 AWS 배포 순서(`deploy.sh`)** 정리.
  - `발표자_대본.html`에 **`다이어그램` 탭** 통합 및 **`★ 핵심 예상 목차(9개)` + 4구역 20개 원터치 버튼 패드**로 전면 개편.

### `2026-12-17` ~ `2026-12-22` — 시험 종료 후 정리 & 아카이브
- **커밋**: `aad2318` (정리), `41d45bc` (`PROJECT_SUMMARY.md`).
- **로컬 정리**: 임시/구버전/원본 녹화 파일 약 `63MB` 삭제 (`build/`, `*.zip`, 수업 공지 PDF, `docs/videos/raw/`, 구버전 `01~04_*.mp4`).
- **폴더 구조화**: 발표 대본·메모 6개 파일을 `docs/presentation/` 하위로 이동.
- **Git 보관 확인**: `origin/main`에 코드·발표자료·시연영상·문서 전체 업로드 완료, 로컬 전용 중요 파일 `0건` 검증(`PRIVATE` 저장소 유지).
- **문서 마무리**: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) 및 본 문서(`DEVELOPMENT_LOG.md`) 작성 완료.

---

## 3. 협업(대화) 진행 방식 요약

이번 프로젝트에서 AI와 협업하며 특히 효과가 좋았던 패턴 4가지입니다.

1. **수정 전 목록 승인**: 대본 용어·약어 치환·사족 삭제·슬라이드 누락분 추가처럼 범위가 넓은 작업은 **페이지별 변경안을 먼저 확인/승인받은 뒤** 반영해 원치 않는 문구 변경을 방지.
2. **직접 실증 검증**: 영상 코덱·정지화면 문제(`00_full_demo.mp4`), GitHub Actions 실패(`pytest` 경로), JS 문법(`node --check`) 등을 추측하지 않고 **브라우저·`ffprobe`·`gh run view`·자동 검증 스크립트로 직접 확인**.
3. **실전 피드백 기반 빠른 반복**: `다이어그램_질문대비.txt`와 `발표자_대본.html`을 발표 당일 피드백(색 과다 → 텍스트 과다 → 모바일 한 손 조작 → 원터치 핵심 목차)에 맞춰 여러 차례 즉시 개선.
4. **마무리 아카이브 자동화**: 시험 종료 후 불필요한 ~`63MB` 정리, `docs/presentation/` 분리, 로컬 전용 파일 0건 검증, 요약·일자별 기록 문서화까지 완료해 언제든 GitHub에서 복원 가능.

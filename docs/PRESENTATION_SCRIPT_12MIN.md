# Online Code Judge 12분 30초 실전 발표 대본 & 심화 Q&A (`Online_Code_Judge_발표용.html` 기준)

> **기준 파일**: [Online_Code_Judge_발표용.html](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표용.html) (**총 `29`장** = 기존 25장 + STEP 1~4 실증 영상 4장 내장, `docs/videos/` 필수 동반)  
> **목표 시간**: **총 12분 30초** (구조 설명 9분 47초 + AWS 콘솔·Gmail 영상 4편 2분 43초) + **질의응답 3분+**  
> **교수님 핵심 기준 반영**: *"어떤 앱인가보다 **프로젝트 구조(격리·보안·분산·복원·관측)**가 중요"* · 백 데이터 사전 적재([seed_demo_data.py](file:///Users/hun/Online_Code_Judge/scripts/seed_demo_data.py)) · 실제 **AWS Management Console + Gmail** 화면 포함 · 테스트 `34/34` 통과 · 멀티 데모 계정(`is_admin` 분리)  
> **제출용 PDF 참고**: [Online_Code_Judge_발표자료.pdf](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표자료.pdf) (25장) · **상세 20분 버전**: [PRESENTATION_SCRIPT.md](file:///Users/hun/Online_Code_Judge/docs/PRESENTATION_SCRIPT.md)

---

## 0. 발표장 실행 & 단축키 치트시트

1. Chrome 또는 Safari로 [Online_Code_Judge_발표용.html](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표용.html) 열기 (`docs/videos/` 폴더가 같은 디렉터리에 있어야 영상 재생됨).
2. **`F`** 키로 전체화면 진입 (배포 URL은 변동되므로 슬라이드에서 제거함; 필요 시 채팅창/QR로 별도 공유).

| 키 | 동작 |
| :--- | :--- |
| **`→`** / **`←`** (또는 `PageDown`/`PageUp`) | 다음 / 이전 슬라이드 (**영상 슬라이드 진입 시 자동 재생**, 이탈 시 자동 정지) |
| **`Space`** | 영상 슬라이드: **재생 / 일시정지** · 일반 슬라이드: **다음 슬라이드** |
| **`R`** | 현재 영상 **처음(0초)부터 다시 재생** |
| **`G`** | **비상용 33초 통합 요약 영상**([00_full_demo.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/00_full_demo.mp4), `33.2s`) 팝업 열기/닫기 (`Esc` 닫기) |
| **하단 호버 툴바** | 마우스를 아래에 대면 `STEP 1 영상`~`STEP 4 영상` 즉시 점프 가능 (Q&A 시 활용) |

---

## 1. 12분 30초 전체 타임라인 (`p.1` ~ `p.29`)

| 구간 | 페이지 | 핵심 내용 & 삽입 영상 | 배정 시간 | 누적 |
| :--- | :---: | :--- | :---: | :---: |
| **도입** | `p.1` ~ `p.2` | 프로젝트 한 줄 정의 + 4단계 흐름 | 0분 30초 | `00:30` |
| **STEP 01** | `p.3` ~ `p.5` | EC2↔실행 분리 이유 · Learner Lab 우회 설계 · 전체 아키텍처 | 1분 40초 | `02:10` |
| **▶ 영상 ①** | **`p.6`** | [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) (**CFN 2-스택 · VPC 3계층 · Secrets · 웹앱**) | **0분 35초** *(35.2s)* | **`02:45`** |
| **STEP 02** | `p.7` ~ `p.12` | *(전환)* VPC 3계층 · ALB 403 우회 차단 · WAFv2 SQLi · ALB 50:50 · ASG 2→6대 | 2분 20초 | `05:05` |
| **▶ 영상 ②** | **`p.13`** | [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) (**WAF SQLi 403 · ALB 50:50 · TG 2/2 Healthy · ASG**) | **0분 43초** *(43.2s)* | **`05:48`** |
| **STEP 03** | `p.14` ~ `p.18` | *(전환)* SQS 큐 분리 + Lambda 4+4+2 Bulkhead · DDB 직접 기록 · Py/JS 100% · *(버그 압축)* | 1분 45초 | `07:33` |
| **▶ 영상 ③** | **`p.19`** | [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) (**SQS 3큐 · Lambda 동시성 4+4 · 채점 · DDB 기록**) | **0분 52초** *(51.5s)* | **`08:25`** |
| **STEP 04** | `p.20` ~ `p.27` | *(전환)* DLQ Redrive · RDS 장애 Degraded Mode · SOAR 403 · *(운영기능 압축)* · CW/SNS Gmail · IaC(34/34) | 3분 15초 | `11:40` |
| **▶ 영상 ④** | **`p.28`** | [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) (**대회/표절 백데이터 · RDS 장애복구 · SOAR · CW · Gmail**) | **0분 33초** *(32.7s)* | **`12:13`** |
| **마무리** | `p.29` | 핵심 요약 1문장 + Q&A 오픈 | 0분 17초 | **`12:30`** |
| **질의응답** | (전체/툴바) | 교수님 Q&A (아래 12선 + 해당 슬라이드/영상 즉시 점프) | **3분+** | **`15:30+`** |

> **시간 방어선**:
> - **`p.14` 진입 시 `06:00` 초과**: `p.18`(Node.js 버그)과 `p.24`(공유 Rate Limit·출제 검증)를 각각 10초 한 문장으로 넘기고, **STEP 04 장애 복원·SOAR·SNS + 영상 ④** 시간을 사수하세요.
> - **시간이 1분 미만 남았을 때**: `p.28` 영상 ④만 틀거나, 어느 슬라이드에서든 **`G`** 키를 눌러 `33초` 통합 요약본(`00_full_demo.mp4`) 1개로 마무리하세요.

---

## 2. 슬라이드별 실전 큐카드 & 대본 (`p.1` ~ `p.29`)

### 도입 (`00:00` ~ `00:30`)

#### `p.1` 표지 (15초)
- **키워드**: `신뢰할 수 없는 코드 격리` · `AWS 17개 서비스 4계층 방어`
- **멘트**: "안녕하세요, `AWS 격리 샌드박스 기반 온라인 코드 채점 시스템`을 발표할 김채현입니다. 오늘은 서비스 화면 기능보다 **외부 사용자의 위험한 코드를 어떻게 안전하게 격리하고, 장애에도 끊기지 않게 설계했는지 AWS 아키텍처와 실제 콘솔 증거 중심**으로 말씀드리겠습니다."

#### `p.2` 목차 : 오늘 살펴볼 4가지 흐름 (15초)
- **키워드**: `① 실행 분리 & IaC` → `② 경계 보안 & 다중 분산` → `③ 비동기 큐 & 격리 채점` → `④ 장애 복원 & 보안·알림 자동화`
- **멘트**: "발표는 사용자가 코드를 제출할 때 AWS 내부에서 거치는 4단계 순서대로 진행하며, **각 단계가 끝날 때마다 실제 AWS Management Console과 Gmail 수신까지 녹화한 영상 4편**을 바로 이어서 보여드리겠습니다."

---

### STEP 01 · 설계 배경 & 전체 아키텍처 (`00:30` ~ `02:45`)

#### `p.3` 1. 왜 '실행 환경'을 웹 서버(EC2)에서 분리했나? (35초)
- **키워드**: `EC2 직접 실행 위험(RCE·탈취·CPU마비)` · `202 즉시 응답` · `SQS → Non-VPC Lambda 분리`
- **멘트**: "만약 사용자가 낸 코드를 웹 서버 EC2에서 직접 돌리면 `os.system` 같은 시스템 명령으로 서버를 장악하거나 DB 비밀번호를 탈취하고, 무한루프 하나로 다른 사람 로그인까지 전부 멈춥니다. 그래서 **웹 서버 EC2는 요청을 받아 `202 Accepted`로 접수만** 하고, 실제 코드 실행은 **메시지 큐 SQS 뒤의 VPC 밖 독립 Lambda**로 완전히 분리했습니다."

#### `p.4` 2. 실습실 계정(Learner Lab)의 제약을 AWS 조합으로 해결 (30초)
- **키워드**: `IAM Role 1개(LabRole)` · `CloudFront 불가 → API GW + WAF` · `Lambda 10슬롯 → 4+4+2`
- **멘트**: "AWS Academy Learner Lab 계정은 새 IAM Role 생성과 CloudFront가 차단되어 있습니다. 배포 전 CLI로 제약을 실측한 뒤, CloudFront 대신 **API Gateway + WAFv2** 조합을, 전체 Lambda 동시성 10개 한도는 **`4+4+2` Bulkhead 격리**를, 소형 RDS 66연결 한도는 **EC2당 풀 8개 제한**으로 우회 설계했습니다."

#### `p.5` 3. 전체 AWS 아키텍처 한눈에 보기 (35초)
- **키워드**: `17개 서비스 2-스택 IaC` · `API GW → WAF → ALB → EC2 ASG` · `SQS → Lambda → DynamoDB/RDS`
- **멘트**: "이 한 장이 전체 구조입니다. 앞단에서 API Gateway와 WAF가 1차 차단하고, VPC 안의 Multi-AZ EC2가 SQS로 채점을 넘깁니다. Non-VPC Lambda가 채점 결과를 DynamoDB에 먼저 기록하면 EC2가 RDS와 동기화하고, 장애나 보안 위협은 EventBridge·CloudWatch·SNS로 자동 대응합니다. 먼저 **이 인프라가 CloudFormation과 VPC에 실제 배포된 화면**부터 보시겠습니다."

#### `p.6` ▶ [영상 ①] 실증 시연 ① : CloudFormation · VPC 3계층 · Secrets Manager & 웹 앱 (35초)
> 재생 파일: [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) *(35.2s, 진입 시 자동 재생)*
- **보이스오버**:
  - *(0~12초 CloudFormation)* "보시는 것처럼 **`online-judge-network`와 `online-judge-platform` 2개 스택이 IaC로 배포 완료**된 실제 콘솔입니다."
  - *(13~23초 VPC Resource Map)* "VPC 리소스 맵을 보면 2개 가용영역에 Public·Private App·Isolated DB **3계층 6개 서브넷**과 무료 **S3·DynamoDB Gateway Endpoint**가 연결되어 있습니다."
  - *(24~35초 Secrets & 웹앱)* "DB 암호와 비밀 헤더는 **Secrets Manager**에 분리했고, 브라우저로 접속한 사이트 상단에는 현재 응답한 실제 **EC2 인스턴스 ID**가 바로 표시됩니다."

---

### STEP 02 · 경계 보안 & VPC 다중 서버 분산 (`02:45` ~ `05:48`)

#### `p.7` STEP 02 위치 확인 : 경계 보안 & VPC 다중 서버 (10초)
- **키워드**: `VPC 3계층` · `ALB 403` · `WAFv2` · `Multi-AZ + ASG`
- **멘트**: "두 번째 흐름은 방금 보신 앞단 영역, 즉 인터넷 요청이 어떻게 걸러지고 두 대의 서버로 분산·확장되는지입니다."

#### `p.8` 4. VPC 네트워크 격리 : Public · Private App · Isolated DB 3계층 (30초)
- **키워드**: `Public(ALB)` · `Private App(EC2)` · `Isolated DB(RDS 3306만 허용)` · `무료 Gateway EP`
- **멘트**: "인터넷에 열린 곳은 Public Subnet의 ALB뿐입니다. EC2는 Private Subnet에서 NAT를 통해서만 아웃바운드 통신을 하고, RDS는 아예 인터넷 경로가 없는 Isolated Subnet에서 EC2 보안그룹의 `3306` 포트만 허용합니다. 여기에 S3·DynamoDB는 무료 Gateway Endpoint로 직결해 NAT 트래픽 비용을 없앴습니다."

#### `p.9` 5. 경계 보안 ① : API Gateway 우회 접속 시 ALB 403 차단 (30초)
- **키워드**: `API GW → X-Origin-Verify 자동 주입` · `ALB 리스너 일치 시만 전달` · `직접 접속 403`
- **멘트**: "WAF나 Throttling을 피해 누군가 ALB 주소로 직접 접근할 수 없도록, 정문인 API Gateway가 Secrets Manager에 저장된 비밀 헤더 `X-Origin-Verify`를 매 요청에 자동 주입합니다. ALB 리스너는 이 헤더 값이 일치할 때만 EC2로 넘기고, 우회 요청은 즉시 `403`을 반환합니다."

#### `p.10` 5. 경계 보안 ② : AWS WAFv2 SQL Injection 공격 차단 (25초)
- **키워드**: `WAFv2` · `SQLi / Common Rule / Rate Limit 1,500` · `/api/submit 예외 처리`
- **멘트**: "다음 관문인 AWS WAFv2는 SQL Injection, Common Rule, 분당 1,500회 폭주를 입구에서 `403`으로 막습니다. 단, 사용자가 제출하는 정상 소스코드 안에는 `SELECT`나 따옴표가 포함될 수 있어 `/api/submit` 경로만 예외로 두고, DB는 파라미터 바인딩으로 방어했습니다."

#### `p.11` 6. 트래픽 분산(ALB) : Multi-AZ EC2 2대 50 : 50 균등 처리 (20초)
- **키워드**: `Target Group 2/2 Healthy` · `1a 10회 : 1b 10회 (50:50)`
- **멘트**: "앞단을 통과한 트래픽은 `us-east-1a`와 `1b` 두 가용영역에 배치된 EC2 2대로 라운드로빈 분산됩니다. 사이트의 20회 연속 요청 테스트를 누르면 10회씩 정확히 `50:50`으로 나눠 처리되는 것을 확인할 수 있습니다."

#### `p.12` 7. 탄력성(Auto Scaling) : 부하 시 EC2 2대 → 최대 6대 자동 증설 (25초)
- **키워드**: `Min 2 / Max 6` · `CPU 40% 또는 응답 1.5초 시 +2대` · `6 × 풀8 = 48 < DB 66`
- **멘트**: "부하가 늘어나 CPU 40% 초과 또는 응답 1.5초 지연이 발생하면 Auto Scaling이 2대씩 최대 6대까지 자동 증설합니다. 이때 소형 RDS의 최대 연결 수가 66개이기 때문에, EC2당 DB 커넥션 풀을 8개로 제한해 **최대 6대가 붙어도 `48 < 66`으로 DB가 터지지 않도록** 안전선을 설계했습니다."

#### `p.13` ▶ [영상 ②] 실증 시연 ② : WAF SQLi 403 · ALB 50:50 분산 · Target Group & ASG (43초)
> 재생 파일: [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) *(43.2s)*
- **보이스오버**:
  - *(0~14초 WAF 차단)* "주소에 SQLi 공격을 넣으면 즉시 **`403 Forbidden`**이 뜨고, AWS WAF 콘솔 `Sampled requests`에 `BLOCK`으로 기록됩니다." *(Space 1초 정지로 `BLOCK` 표시 강조)*
  - *(15~28초 ALB 50:50)* "이어서 사이트에서 `ALB 분산 테스트 20회`를 누르면 **`1a` 10건, `1b` 10건으로 50:50 분산**됩니다."
  - *(29~43초 TG & ASG)* "EC2 Target Group 콘솔에서 `2/2 Healthy` 상태와 Auto Scaling Min 2 ~ Max 6 정책까지 실제로 동작 중임을 확인합니다."

---

### STEP 03 · 비동기 큐 · 격리 Lambda · DynamoDB (`05:48` ~ `08:25`)

#### `p.14` STEP 03 위치 확인 : 비동기 큐 · 격리 Lambda · DynamoDB (10초)
- **키워드**: `SQS 언어별 큐` · `Lambda 4+4+2` · `Non-VPC → DynamoDB 직접 기록`
- **멘트**: "세 번째 흐름은 코드 제출 이후, 뒷단의 비동기 큐와 격리 Lambda 채점 파이프라인입니다."

#### `p.15` 8. 비동기 큐(SQS) 분리 & Lambda 4+4+2 동시성 격리(Bulkhead) (35초)
- **키워드**: `Python 큐 · JS 큐 분리` · `최대 동시성 4+4 제한` · `Run·SOAR용 2슬롯 보장`
- **멘트**: "Python과 Node.js 채점 큐를 분리하고, 각 SQS 트리거의 **최대 동시성을 `4`개씩**으로 묶었습니다. Learner Lab 전체 Lambda 동시성 한도가 10개이기 때문에, Python 폭주가 나도 나머지 JS 큐와 실시간 `Run`·보안 SOAR Lambda용 2개 슬롯이 굶지 않도록 **Bulkhead(격벽) 패턴**을 적용했습니다."

#### `p.16` 9. [실제 코드 ↔ 결과] EC2 → SQS 큐 전송 & Lambda → DynamoDB 직접 기록 (25초)
- **키워드**: `store.py send_message` · `Lambda update_item(ConditionExpression)` · `멱등성 보장`
- **멘트**: "왼쪽 코드처럼 EC2는 `send_message`로 SQS에 JSON만 넣고 즉시 `202`를 반환합니다. 오른쪽처럼 Non-VPC Lambda는 채점을 끝내면 DynamoDB에 직접 결과를 쓰는데, `ConditionExpression`으로 `PENDING` 상태일 때만 갱신해 SQS 중복 전달에도 **멱등성**이 깨지지 않습니다."

#### `p.17` 9. Python & Node.js 실시간 채점 실증 & 성공률 100% (20초)
- **키워드**: `Python 67~82ms · Node.js 235~242ms` · `CloudWatch Invocations 100%`
- **멘트**: "다국어 채점기 2종 모두 실제 AWS 환경에서 Error 0, 성공률 100%로 안정 동작합니다."

#### `p.18` 10. 실제 AWS 배포 중 발견해 고친 Node.js Lambda 버그 (15초 · *단축 가능*)
- **키워드**: `SQS S3 테스트 이벤트 3번째 인자 callback` · `타입 가드 + DLQ Redrive 복구`
- **멘트**: "실제 배포 당시 Node.js 핸들러 3번째 인자로 AWS `callback` 함수가 들어와 테스트 이벤트에서 오류가 났는데, 타입 가드를 추가해 해결하고 멈춰 있던 작업은 DLQ Redrive로 즉시 정상 복구했습니다."

#### `p.19` ▶ [영상 ③] 실증 시연 ③ : SQS 3큐 · Lambda 동시성 4+4 · 다국어 채점 & DynamoDB (52초)
> 재생 파일: [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) *(51.5s)*
- **보이스오버**:
  - *(0~18초 SQS & Lambda 콘솔)* "SQS 콘솔의 `python`, `javascript`, `dlq` 3개 큐와 각 **Lambda 트리거의 `최대 동시성: 4`** 설정, 그리고 성공률 100% 모니터링 화면입니다." *(Space 1초 정지로 `최대 동시성: 4` 강조)*
  - *(19~36초 웹 다국어 채점)* "웹에서 Python과 JavaScript 정답 코드를 연달아 제출하면 각각 수십~수백 ms 만에 `ACCEPTED`로 채점됩니다."
  - *(37~52초 DynamoDB)* "방금 채점된 두 건이 **DynamoDB `Explore items`**에 `language`, `status=ACCEPTED`, `rds_synced` 속성과 함께 즉시 기록된 모습입니다."

---

### STEP 04 · 장애 복원 · 보안 자동화 · 관측 & 알림 (`08:25` ~ `12:30`)

#### `p.20` STEP 04 위치 확인 : 장애 복원 · 보안 자동화 · 관측/알림 (10초)
- **키워드**: `DLQ & RDS 장애 복원` · `SOAR 403` · `CloudWatch → SNS → Gmail`
- **멘트**: "마지막 STEP 04는 이 시스템이 **장애와 보안 공격을 어떻게 스스로 견디고 복구하며 알리는지**입니다."

#### `p.21` 11. 장애 복원 ① : 실패 작업 격리(DLQ) & Redrive(재투입 복구) (30초)
- **키워드**: `maxReceiveCount=2` · `DLQ 격리 + SYSTEM_ERROR` · `Redrive 재투입 복구`
- **멘트**: "채점이 2회 연속 실패하면 무한 재시도로 큐를 막지 않도록 즉시 `SYSTEM_ERROR`로 종료하고 **실패 격리함(DLQ)**으로 보냅니다. 장애 원인 해결 후 콘솔이나 관리자 화면에서 `Redrive`를 누르면 격리됐던 작업이 본 큐로 돌아가 정상 `ACCEPTED`로 복구됩니다."

#### `p.22` 12. 장애 복원 ② : RDS 장애 시 Degraded Mode(임시 우회) 무중단 채점 (40초)
- **키워드**: `Circuit Breaker OPEN` · `TTLCache + DynamoDB` · `복구 시 rds_synced=false 자동 동기화`
- **멘트**: "가장 중요한 구조 중 하나인 **RDS 무중단 장애 복원**입니다. DB가 죽으면 Circuit Breaker가 25초간 차단기를 열어 웹 서버 마비를 막고, 즉시 **메모리 TTLCache와 DynamoDB로 우회하는 Degraded Mode**로 전환합니다. 따라서 **RDS가 죽어 있는 동안에도 문제 조회와 코드 채점이 계속 통과**하며, DB가 살아나면 밀린 `rds_synced=false` 이력을 백그라운드에서 자동 동기화합니다."

#### `p.23` 13. 3중 보안 샌드박스 & SOAR(보안 위반 자동 차단) (35초)
- **키워드**: `AST·자원제한·격리 3중 방어` · `3회 위반 → EventBridge → SOAR Lambda` · `DynamoDB 60초 쿨다운 403`
- **멘트**: "악성코드는 1차 AST 구문 차단, 2차 CPU·메모리·프로세스 제한, 3차 격리 환경으로 3중 방어합니다. 끝내지 않고, **같은 사용자가 3회 이상 보안 위반 시 EventBridge가 SOAR Lambda를 자동 트리거**해 DynamoDB 차단 목록에 올리고 4번째 요청부터는 입구에서 `403`으로 차단합니다."

#### `p.24` 14. 운영 기능 : 공유 Rate Limit(429) & 출제 자동 검증 (15초 · *단축 가능*)
- **키워드**: `DynamoDB 다중 EC2 공유 카운터(429)` · `Workflow Lambda 자동 검증 후 공개`
- **멘트**: "운영 안정화를 위해 EC2 여러 대가 DynamoDB로 분당 20회 Rate Limit을 공유해 `429`를 반환하고, 신규 문제는 Workflow Lambda가 정답 테스트를 통과해야만 공개됩니다."

#### `p.25` 15. 관측성 ① : CloudWatch 통합 대시보드 & Logs Insights 실시간 분석 (20초)
- **키워드**: `1개 통합 대시보드(CPU·Lambda·제출·차단)` · `Logs Insights 30건 즉시 집계`
- **멘트**: "관측성 측면에서는 EC2 CPU부터 Lambda 제출·정답·시간초과·보안차단 지표를 **CloudWatch 단일 대시보드**로 통합하고, `Logs Insights` 쿼리로 언어별 판정 분포를 실시간 집계합니다."

#### `p.26` 15. 관측성 ② : 보안 위반 1건 발생 → CloudWatch 경보 → SNS Gmail 수신 (25초)
- **키워드**: `MetricFilter >= 1` · `OK → ALARM` · `SNS → 실제 Gmail 경보 수신`
- **멘트**: "로그에서 보안 차단 지표가 1건이라도 잡히면 CloudWatch Alarm이 `OK`에서 `ALARM` 상태로 전환되고, SNS 토픽을 통해 관리자 **Gmail로 경보 메일이 즉시 발송**되는 폐루프가 완성됩니다."

#### `p.27` 16. IaC(코드형 인프라) · 비밀키 분리 · 운영 최적화 (20초)
- **키워드**: `CFN 2-스택 + S3 수명주기` · `단위 테스트 34/34` · `백 데이터(seed_demo_data.py) · 권한 분리`
- **멘트**: "이 모든 17개 AWS 리소스는 CloudFormation 2-스택으로 자동 배포·삭제하며 S3 감사로그 수명주기까지 자동화했습니다. `is_admin` 기반 멀티 데모 계정 권한 분리, 백 데이터 적재 스크립트, 단위 테스트 **34/34 통과**를 마쳤습니다. 마지막 STEP 04 실증 영상을 보시겠습니다."

#### `p.28` ▶ [영상 ④] 실증 시연 ④ : 대회/표절 · RDS 25초 장애 복구 · SOAR · CloudWatch & Gmail (33초)
> 재생 파일: [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) *(32.7s)*
- **보이스오버**:
  - *(0~12초 백데이터 & RDS 장애)* "사전 적재된 **실시간 ICPC 대회 스코어보드·표절 100% 탐지** 화면에 이어, **RDS 25초 장애(`Degraded Mode`) 중에도 채점이 통과하고 복구 후 자동 동기화**되는 모습입니다."
  - *(13~23초 보안 차단 & CW)* "`os.system` 악성코드가 `SECURITY_BLOCKED`로 잡히면 **CloudWatch 대시보드와 경보**가 즉시 `ALARM`으로 바뀝니다."
  - *(24~33초 Gmail)* "**실제 제 Gmail 수신함에 방금 도착한 `ALARM: online-judge-security-blocked` 경보 메일**까지 확인했습니다." *(Space 1초 정지 강조)*

---

### 마무리 & Q&A (`12:13` ~ `12:30`+)

#### `p.29` Thank you! (17초)
- **멘트**: "정리하면 이 프로젝트는 단순 채점 앱이 아니라 **경계 보안·트래픽 분산·비동기 격리·무중단 장애 복원·보안 자동 관제**까지를 CloudFormation으로 완결한 AWS 클라우드 아키텍처입니다. 경청해 주셔서 감사합니다. 질문 받겠습니다."

---

## 3. 아키텍처 중심 심화 Q&A 12선 *(질의응답 필수 대비)*

> **발표장 팁**: 질문이 나오면 하단 툴바나 번호(`#페이지`)로 해당 아키텍처 장표 또는 `STEP 1~4 영상`을 띄워 증거를 보여주며 답변하세요.

### A. 네트워크 · 경계 보안 (`p.8`~`p.10`, `STEP 2 영상`)
1. **Q. 왜 CloudFront 대신 API Gateway(HTTP API)를 썼나요?**  
   - **A**: Learner Lab에서 `cloudfront`가 IAM으로 차단(`DENIED`)됨을 사전 CLI로 실측했습니다. 커스텀 도메인 없이 관리형 HTTPS를 제공하고, `X-Origin-Verify` 헤더 주입으로 ALB 우회 접속을 `403` 차단하는 가장 깔끔한 대안입니다. (`p.4`, `p.9`)
2. **Q. API Gateway → ALB 구간이 HTTP 평문인데 헤더가 탈취되지 않나요?**  
   - **A**: Learner Lab에서 Route 53/커스텀 도메인 등록이 불가해 ALB에 ACM 인증서를 붙일 수 없는 제약 때문입니다. AWS 내부 백본 경유 + Secrets Manager 기반 비밀 헤더로 우회를 막았고, 상용 계정이라면 커스텀 도메인 + ACM 443 HTTPS 리스너로 즉시 전환합니다.
3. **Q. WAF가 `/api/submit`을 예외 처리하면 그 경로로 SQL Injection이 들어오지 않나요?**  
   - **A**: 코드 제출 본문에는 따옴표·`SELECT`·`OR` 같은 문자열이 정상 코드로 포함돼 WAF 오탐이 발생합니다. 대신 백엔드 DB 계층은 100% **파라미터 바인딩(Prepared Statement)**과 Pydantic 입력 검증으로 SQLi를 원천 차단하고, 소스코드 보안은 Lambda 3중 샌드박스가 전담하도록 책임을 분리했습니다. (`p.10`, `p.23`)

### B. 서버리스 · 큐 · 데이터 정합성 (`p.15`~`p.17`, `STEP 3 영상`)
4. **Q. 왜 Lambda를 VPC 밖에 두고 DynamoDB에 먼저 쓰나요?**  
   - **A**: Non-VPC Lambda는 ENI 콜드스타트가 없고, 무엇보다 사용자 코드가 탈출하더라도 Private Isolated Subnet의 RDS에 네트워크적으로 접근 자체가 불가능합니다. 판정은 DynamoDB에 먼저 기록하고 EC2가 폴링/백그라운드 동기화로 RDS에 반영합니다. (`p.3`, `p.16`)
5. **Q. SQS Standard 큐는 중복 전달(At-least-once)이 발생하는데 두 번 채점되면 어떻게 되나요?**  
   - **A**: DynamoDB 반영 시 `ConditionExpression="#st = :pending"` 조건부 업데이트와 RDS `ON DUPLICATE KEY UPDATE`로 **멱등성(Idempotency)**을 보장해, 같은 메시지가 두 번 처리돼도 집계·리더보드·SNS 알림이 중복되지 않습니다. (`p.16`)
6. **Q. RDS 장애 시 Degraded Mode에서 동기화 전에 EC2가 죽으면 데이터가 유실되나요?**  
   - **A**: 유실되지 않습니다. 판정 원본은 이미 **DynamoDB(`rds_synced=false`)**와 **S3 `submissions/`**에 영구 저장돼 있으므로, 살아남은 다른 EC2나 재시작된 EC2가 `rds_synced=false` 항목을 읽어 RDS에 재동기화합니다. (`p.22`)
7. **Q. 왜 Lambda 동시성을 `4+4+2`로 나눴나요?**  
   - **A**: Learner Lab 계정 전체 Lambda 동시성 한도가 10개입니다. Python·JS SQS 트리거를 각각 4로 제한(Bulkhead 패턴)해야 채점 폭주 중에도 나머지 2슬롯으로 실시간 `Run`과 보안 SOAR Lambda가 기아 상태에 빠지지 않습니다. (`p.15`)

### C. DB · 확장성 · 장애 격리 (`p.8`, `p.12`, `p.21`~`p.23`)
8. **Q. RDS를 Single-AZ(1대)로 쓰면서 왜 DB 서브넷을 2개 AZ에 만들었나요?**  
   - **A**: AWS RDS `DBSubnetGroup` 규격상 최소 2개 AZ가 필수입니다. 서브넷은 2개 AZ에 배치하되 `MultiAZ: false`로 설정해 실습실 예산과 제약을 준수했습니다. (`p.4`, `p.8`)
9. **Q. ASG로 EC2가 최대 6대로 늘어나면 소형 RDS(`db.t3.micro`, 연결 66개)가 터지지 않나요?**  
   - **A**: 인스턴스당 커넥션 풀을 `8개`로 고정해 최대 `6 × 8 = 48 < 66`을 유지하고, 초과 트래픽은 Circuit Breaker(Degraded Mode)와 동시 요청 64건 Load Shedding(`503`)으로 방어합니다. (`p.12`)
10. **Q. 사용자가 제출 후 브라우저를 바로 닫으면 RDS에 반영이 안 되나요?**  
    - **A**: 제출 접수 시 백그라운드 Reconcile 스레드가 병행 동작하고, Lambda 자체가 DynamoDB에 직접 판정을 쓰므로 브라우저를 닫아도 결과는 유실되지 않습니다.

### D. 운영 · 비용 · 실무 전환 (`p.24`~`p.27`, `STEP 1/4 영상`)
11. **Q. Learner Lab 비용 관리는 어떻게 했고, 비용 최적화 포인트는 뭔가요?**  
    - **A**: S3·DynamoDB 트래픽은 무료 **VPC Gateway Endpoint**로 NAT 과금을 없앴고, 감사 로그는 **S3 수명주기(감사로그 30일·임시파일 1일 만료)**, DynamoDB는 **On-Demand + 24h TTL**, 개발 시 `ENV=dev`(단일 NAT)와 `scripts/teardown.sh` 원클릭 삭제로 예산을 통제했습니다. (`p.8`, `p.27`)
12. **Q. 실무 환경(제약 없는 상용 계정)으로 옮긴다면 무엇을 가장 먼저 바꾸겠나요?**  
    - **A**: ① `CloudFront + ACM + WAF(Edge)`로 전 구간 HTTPS 및 정적 UI 캐싱, ② `RDS Multi-AZ + RDS Proxy`로 DB 고가용성·커넥션 풀링 강화, ③ Lambda 동시성 상향 및 `ECR` 기반 C++/Java 컨테이너 런타임 추가, ④ `KMS CMK` 암호화 적용입니다.

# Online Code Judge 13분 실전 발표 대본 & 심화 Q&A 16선 (`Online_Code_Judge_발표용.html` 기준)

> **기준 파일**: [Online_Code_Judge_발표용.html](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표용.html) (**총 `29`장** = 본 슬라이드 25장 + STEP 1~4 실증 영상 4장, `docs/videos/` 동반)  
> **목표 시간**: **약 13분** (슬라이드 구조 설명 `약 10분` + AWS 콘솔·Gmail 영상 4편 `2분 43초`) + **질의응답 `3분+`** *(총 15~16분 프레임)*  
> **교수님 핵심 기준**: *"어떤 앱인가보다 **프로젝트 구조(격리·보안·분산·복원·관측)**가 중요"* · 백 데이터 사전 적재([seed_demo_data.py](file:///Users/hun/Online_Code_Judge/scripts/seed_demo_data.py)) · **실제 AWS Management Console + Gmail** 화면 · 테스트 `34/34` 통과 · 멀티 데모 계정(`is_admin` 분리)  
> **제출용 PDF**: [Online_Code_Judge_발표자료.pdf](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표자료.pdf) (25장) · **상세 20분 풀 버전**: [PRESENTATION_SCRIPT.md](file:///Users/hun/Online_Code_Judge/docs/PRESENTATION_SCRIPT.md)

---

## 0. 발표장 실행 & 단축키 치트시트

1. Chrome 또는 Safari로 [Online_Code_Judge_발표용.html](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표용.html) 열기 (`docs/videos/` 폴더와 같은 경로 유지).
2. **`F`** 키로 전체화면 진입 (배포 URL은 재배포 시마다 바뀌므로 슬라이드에서 제거함 · 공유 시 단축 URL 또는 채팅창 이용).

| 키 | 동작 |
| :--- | :--- |
| **`→`** / **`←`** (또는 `PageDown`/`PageUp`) | 다음 / 이전 슬라이드 (**영상 슬라이드 진입 시 자동 재생**, 이탈 시 자동 정지) |
| **`Space`** | 영상 슬라이드: **재생 / 일시정지** · 일반 슬라이드: **다음 슬라이드** |
| **`R`** | 현재 영상 **처음(0초)부터 다시 재생** |
| **`G`** | **비상용 33초 통합 요약 영상**([00_full_demo.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/00_full_demo.mp4), `33.2s`) 팝업 열기/닫기 (`Esc` 닫기) |
| **하단 호버 툴바** | 마우스를 아래로 내리면 `STEP 1 영상`~`STEP 4 영상` 즉시 점프 (질의응답 시 증거 제시용) |

---

## 1. 13분 전체 타임라인 (`p.1` ~ `p.29`)

> **진행 리듬**: 먼저 각 STEP의 아키텍처 슬라이드로 *"왜 이렇게 쪼개고 막았는지"* 설명하고, 각 STEP이 끝나는 **`p.6`, `p.13`, `p.19`, `p.28`**에서 실제 AWS Management Console 영상으로 바로 증명하는 **4사이클(`설명 → 콘솔 실증`)** 구조입니다.

| 구간 | 페이지 | 핵심 내용 & 삽입 영상 | 배정 시간 | 누적 |
| :--- | :---: | :--- | :---: | :---: |
| **도입** | `p.1` ~ `p.2` | 프로젝트 핵심 주제 정의 + 4가지 설계 흐름 | 0분 45초 | `00:45` |
| **STEP 01** | `p.3` ~ `p.5` | EC2↔실행 분리 이유 · Learner Lab 우회 설계 · 전체 AWS 아키텍처 | 1분 55초 | `02:40` |
| **▶ 영상 ①** | **`p.6`** | [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) (**CFN 2-스택 · VPC 3계층 · Secrets · 웹앱**) | **0분 35초** *(35.2s)* | **`03:15`** |
| **STEP 02** | `p.7` ~ `p.12` | *(전환)* VPC 3계층 격리 · ALB 403 우회 차단 · WAFv2 SQLi · ALB 50:50 · ASG(2→6대) | 2분 25초 | `05:40` |
| **▶ 영상 ②** | **`p.13`** | [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) (**WAF SQLi 403 · ALB 50:50 · TG 2/2 Healthy · ASG**) | **0분 43초** *(43.2s)* | **`06:23`** |
| **STEP 03** | `p.14` ~ `p.18` | *(전환)* SQS 큐 분리 + Lambda `4+4+2` Bulkhead · DDB 직접 기록 · 다국어 100% · JS 버그 | 2분 05초 | `08:28` |
| **▶ 영상 ③** | **`p.19`** | [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) (**SQS 3큐 · Lambda 동시성 4+4 · 채점 · DDB 기록**) | **0분 52초** *(51.5s)* | **`09:20`** |
| **STEP 04** | `p.20` ~ `p.27` | *(전환)* DLQ Redrive · RDS 장애 Degraded Mode · 3중 샌드박스/SOAR · 운영 · CW/SNS Gmail · IaC | 2분 50초 | `12:10` |
| **▶ 영상 ④** | **`p.28`** | [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) (**대회/표절 백데이터 · RDS 장애복구 · SOAR · CW · Gmail**) | **0분 33초** *(32.7s)* | **`12:43`** |
| **마무리** | `p.29` | 아키텍처 핵심 요약 + Q&A 시작 | 0분 17초 | **`13:00`** |
| **질의응답** | (전체/툴바) | 교수님 Q&A (**아래 심화 16선** + 해당 슬라이드/영상 점프) | **3분+** | **`16:00+`** |

> **시간 조절 가이드 (10~15분 사수)**:
> - **여유 있을 때 (`13분~14분`)**: 아래 대본 그대로 천천히 또박또박 읽고, 영상 4편에서 핵심 콘솔 숫자(`BLOCK`, `2/2 Healthy`, `최대 동시성: 4`, `ALARM`)마다 `Space`로 1~2초 멈춰서 짚어줍니다.
> - **빠르게 11분 내 끝내야 할 때 (`p.14` 진입 시 `06:30` 초과)**: `p.18`(JS 버그)과 `p.24`(공유 Rate Limit·출제 검증)를 각각 한 문장(10초)으로 압축하고, **STEP 04(DLQ·RDS 장애 복원·SOAR·SNS)와 영상 ④** 시간은 줄이지 마세요.
> - **비상 시 (`1분 미만 잔여`)**: 어느 페이지에서든 **`G`** 키로 `33초` 통합 요약 영상([00_full_demo.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/00_full_demo.mp4))만 보여주고 마무리합니다.

---

## 2. 슬라이드별 실전 큐카드 & 대본 (`p.1` ~ `p.29`)

### 도입 (`00:00` ~ `00:45`)

#### `p.1` 표지 (15초)
- **키워드**: `신뢰할 수 없는 코드 격리` · `AWS 17개 서비스 4계층 구조`
- **멘트**: "안녕하세요, `AWS 격리 샌드박스 기반 온라인 코드 채점 시스템`을 발표할 김채현입니다. 오늘은 앱 기능보다 **외부 사용자의 위험한 코드를 어떻게 네트워크·서버·실행 계층에서 완전히 격리하고, DB 장애와 보안 공격까지 무중단으로 견디게 설계했는지** AWS 아키텍처와 실제 콘솔 영상 중심으로 설명드리겠습니다."

#### `p.2` 목차 : 오늘 살펴볼 4가지 흐름 (20초)
- **키워드**: `① 실행 분리 & 제약 우회` → `② 경계 보안 & 다중 분산` → `③ 비동기 큐 & 격리 채점` → `④ 장애 복원 & 보안·알림 폐루프`
- **멘트**: "발표는 코드가 제출될 때 AWS 내부에서 흐르는 4단계 순서로 진행합니다. 실행 분리 배경, 경계 보안·다중 분산, 비동기 큐·격리 채점, 마지막으로 장애 복원과 보안·관제 폐루프까지 보고, 각 단계 끝마다 **실제 AWS 콘솔 영상 4편**으로 바로 증명하겠습니다."

---

### STEP 01 · 설계 배경 & 전체 아키텍처 (`00:45` ~ `03:15`)

#### `p.3` 1. 왜 '실행 환경'을 웹 서버(EC2)에서 분리했나? (35초)
- **키워드**: `EC2 직접 실행 3대 위험` · `202 즉시 접수` · `SQS + Non-VPC Lambda 완전 분리`
- **멘트**: "첫 번째 설계 결단은 **웹 서버와 채점 실행 환경의 물리적 분리**입니다. 사용자 코드를 웹 서버 EC2에서 직접 돌리면 `os.system`으로 서버를 장악당하거나 DB 암호를 탈취당하고, 무한루프 하나로 다른 사용자 요청까지 전부 마비됩니다. 그래서 **EC2는 요청을 받아 `202` 응답으로 접수만** 하고, 실제 실행은 **SQS 뒤 VPC 바깥의 독립 Lambda**가 전담하게 분리했습니다."

#### `p.4` 2. 실습실 계정(Learner Lab)의 제약을 AWS 조합으로 해결 (30초)
- **키워드**: `IAM Role 1개(LabRole)` · `CloudFront 불가 → API GW + WAF` · `Lambda 10슬롯 → 4+4+2`
- **멘트**: "AWS Academy Learner Lab 계정의 권한 제약도 서비스 조합으로 해결했습니다. 배포 전 CLI로 실측하니 새 IAM Role 생성과 CloudFront가 막혀 있어, 기존 `LabRole` 하나만 재사용하고 CloudFront 대신 **API Gateway + WAFv2**를 조합했습니다. 또 Lambda 동시성 10개 한도는 **`4+4+2` 칸막이**로, 소형 RDS 66연결 한도는 **EC2당 풀 8개 제한**으로 우회 설계했습니다."

#### `p.5` 3. 전체 AWS 아키텍처 한눈에 보기 (35초)
- **키워드**: `17개 AWS 서비스 · 2-스택 IaC` · `API GW → WAF → ALB → EC2 → SQS → Lambda → DynamoDB/RDS`
- **멘트**: "전체 AWS 아키텍처입니다. 정문 API Gateway와 WAF를 통과한 요청이 Public ALB를 거쳐 Private Subnet의 EC2 2대로 분산됩니다. 코드가 제출되면 EC2가 언어별 SQS 큐로 보내고, **VPC 밖 Lambda**가 3중 샌드박스에서 채점해 **DynamoDB에 결과를 먼저 씁니다**. 이후 EC2가 RDS·S3와 동기화하고, 장애와 위협은 **EventBridge, SOAR, CloudWatch, SNS**로 이어집니다. 먼저 배포된 실제 AWS 화면을 보시겠습니다."

#### `p.6` ▶ [영상 ①] 실증 시연 ① : CloudFormation · VPC 3계층 · Secrets Manager & 웹 앱 (35초)
> 재생 파일: [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) *(35.2s · 진입 시 자동 재생)*
- **보이스오버**:
  - *(0~12초 CloudFormation)* "실제 AWS 콘솔입니다. 네트워크 스택 `online-judge-network`와 플랫폼 스택 `online-judge-platform`이 **CloudFormation 2-스택으로 배포 완료**된 상태를 보실 수 있습니다."
  - *(13~23초 VPC Resource Map)* "VPC 리소스 맵을 열면 `1a`와 `1b` 두 가용영역에 걸쳐 Public, Private App, Isolated DB **3계층 6개 서브넷**이 나뉘어 있고, 맨 오른쪽에 무료 **S3와 DynamoDB Gateway Endpoint**까지 연결돼 있습니다."
  - *(24~35초 Secrets & 웹앱)* "DB 암호와 비밀 헤더는 **Secrets Manager**에 분리 저장했고, 이제 실제 서비스 화면으로 들어가 보면 상단에 지금 내 요청을 처리한 **실제 EC2 인스턴스 ID와 가용영역**이 그대로 출력됩니다."

---

### STEP 02 · 경계 보안 & VPC 다중 서버 분산 (`03:15` ~ `06:23`)

#### `p.7` STEP 02 위치 확인 : 경계 보안 & VPC 다중 서버 (10초)
- **키워드**: `앞단 경계(API GW·WAF)` · `VPC 3계층` · `ALB + Multi-AZ Auto Scaling`
- **멘트**: "두 번째는 앞단 경계 영역으로, 공격은 입구에서 막고 정상 요청만 다중 EC2로 분산하는 구조입니다."

#### `p.8` 4. VPC 네트워크 격리 : Public · Private App · Isolated DB 3계층 (30초)
- **키워드**: `Public(ALB)` · `Private App(EC2 + NAT)` · `Isolated DB(RDS 3306)` · `무료 Gateway Endpoint`
- **멘트**: "VPC는 3계층으로 격리했습니다. 인터넷과 맞닿는 곳은 Public Subnet의 ALB뿐이고, EC2는 외부 직통 접근이 불가능한 Private Subnet에서 NAT를 통해서만 아웃바운드 통신을 합니다. RDS MySQL은 **인터넷 경로가 아예 없는 Isolated Subnet**에 넣고 EC2 보안그룹의 `3306` 포트만 열었으며, S3와 DynamoDB 트래픽은 무료 **Gateway Endpoint**로 직결해 NAT 비용을 없앴습니다."

#### `p.9` 5. 경계 보안 ① : API Gateway 우회 접속 시 ALB 403 차단 (25초)
- **키워드**: `직접 ALB 우회 방지` · `API GW → X-Origin-Verify 자동 주입` · `ALB 헤더 검증 후 403`
- **멘트**: "누군가 WAF를 피해 ALB 주소로 직접 접속하는 우회를 막기 위해, 정문 API Gateway가 Secrets Manager 기반 비밀 헤더 `X-Origin-Verify`를 매 요청에 자동 주입합니다. ALB 리스너는 이 헤더가 일치할 때만 EC2로 전달하고, 없으면 즉시 `403`으로 차단합니다."

#### `p.10` 5. 경계 보안 ② : AWS WAFv2 SQL Injection 공격 차단 (25초)
- **키워드**: `WAFv2` · `SQLi / Common Rule / Rate Limit 1,500` · `/api/submit 오탐 방지 예외`
- **멘트**: "ALB 앞단 **AWS WAFv2**는 SQL Injection, Common Rule, 분당 1,500회 폭주를 입구에서 `403` 차단합니다. 단, 코드 제출 본문엔 `SELECT`나 따옴표가 정상 코드로 들어가므로 `/api/submit`만 예외 처리하고, DB 쿼리는 100% **파라미터 바인딩**으로 방어해 오탐과 SQLi를 모두 해결했습니다."

#### `p.11` 6. 트래픽 분산(ALB) : Multi-AZ EC2 2대 50 : 50 균등 처리 (20초)
- **키워드**: `Multi-AZ 1a · 1b` · `Target Group 2/2 Healthy` · `20회 테스트 → 10:10 균등 분산`
- **멘트**: "정상 요청은 `us-east-1a`와 `1b` 두 가용영역의 `Healthy` EC2 2대로 라운드로빈 분산됩니다. 사이트의 20회 분산 테스트를 누르면 `1a` 10회, `1b` 10회로 정확히 `50:50` 균등 처리됩니다."

#### `p.12` 7. 탄력성(Auto Scaling) : 부하 시 EC2 2대 → 최대 6대 자동 증설 (25초)
- **키워드**: `Min 2 / Max 6` · `CPU 40% 또는 응답 1.5초 시 +2대` · `6 × 풀8 = 48 < DB 66`
- **멘트**: "CPU 40% 초과나 응답 1.5초 지연 시 Auto Scaling이 2대씩 최대 6대까지 증설합니다. 소형 RDS(`db.t3.micro`)의 연결 한도가 66개이므로, EC2당 DB 풀을 8개로 제한해 **최대 6대가 붙어도 `48 < 66`으로 DB 고갈을 막았습니다**."

#### `p.13` ▶ [영상 ②] 실증 시연 ② : WAF SQLi 403 · ALB 50:50 분산 · Target Group & ASG (43초)
> 재생 파일: [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) *(43.2s)*
- **보이스오버**:
  - *(0~14초 WAF 차단 & 콘솔)* "URL 파라미터에 SQL Injection을 넣어 요청하면 즉시 **`403 Forbidden`**이 뜨고, AWS WAFv2 콘솔의 **`Sampled requests` 목록에 방금 차단된 `BLOCK` 로그**가 그대로 잡히는 모습입니다." *(Space 1초 일시정지 후 `BLOCK` 강조)*
  - *(15~28초 ALB 50:50)* "이어서 사이트에서 `ALB 분산 테스트 20회`를 실행하면 `us-east-1a` 10건, `1b` 10건으로 정확히 `50:50` 분산 처리됩니다."
  - *(29~43초 TG & ASG)* "EC2 Target Group 콘솔에서는 `2/2 Healthy` 상태를, Auto Scaling 그룹 콘솔에서는 최소 2대~최대 6대 정책과 실제 스케일링 활동 이력을 확인하실 수 있습니다."

---

### STEP 03 · 비동기 큐 · 격리 Lambda · DynamoDB (`06:23` ~ `09:20`)

#### `p.14` STEP 03 위치 확인 : 비동기 큐 · 격리 Lambda · DynamoDB (10초)
- **키워드**: `언어별 SQS 큐` · `Lambda 4+4+2` · `Non-VPC → DynamoDB 직접 기록`
- **멘트**: "세 번째는 제출 버튼 이후 뒷단에서 동작하는 비동기 큐와 격리 Lambda 채점 계층입니다."

#### `p.15` 8. 비동기 큐(SQS) 분리 & Lambda 4+4+2 동시성 격리(Bulkhead) (35초)
- **키워드**: `Python 큐 · JS 큐 분리` · `최대 동시성 4+4` · `Run·SOAR용 2슬롯 보장`
- **멘트**: "Python과 Node.js 채점 큐를 분리하고 각 SQS 트리거의 **`MaximumConcurrency`를 `4`개씩**으로 묶었습니다. 실습실 Lambda 전체 한도가 10개뿐이라, Python 폭주가 날 때 Node.js 채점과 실시간 `Run`·보안 `SOAR Lambda`가 멈추지 않도록 **`4+4+2` Bulkhead(격벽) 패턴**으로 항상 2슬롯을 보장했습니다."

#### `p.16` 9. [실제 코드 ↔ 결과] EC2 → SQS 큐 전송 & Lambda → DynamoDB 직접 기록 (25초)
- **키워드**: `store.py send_message` · `Lambda → DynamoDB ConditionExpression` · `At-least-once 멱등성`
- **멘트**: "왼쪽 코드처럼 EC2는 `send_message`로 큐에 JSON만 던지고 끝냅니다. 오른쪽 Non-VPC Lambda는 RDS 대신 **DynamoDB에 `update_item`으로 직접 결과를 쓰며**, `ConditionExpression`으로 `PENDING` 상태일 때만 갱신해 SQS 중복 전달에도 **멱등성**을 지켰습니다."

#### `p.17` 9. Python & Node.js 실시간 채점 실증 & 성공률 100% (15초)
- **키워드**: `Python · Node.js 다국어 샌드박스` · `CloudWatch Error 0 · 성공률 100%`
- **멘트**: "Python 3.11과 Node.js 20 채점 Lambda 모두 실제 AWS에서 에러 `0`건, 성공률 `100%`로 안정 동작합니다."

#### `p.18` 10. 실제 AWS 배포 중 발견해 고친 Node.js Lambda 버그 (15초 · *단축 시 10초*)
- **키워드**: `AWS Lambda 3번째 인자 callback 함수 전달` · `타입 가드 + DLQ Redrive 복구`
- **멘트**: "배포 중 AWS 런타임이 Node.js 3번째 인자에 `callback` 함수를 자동 전달해 S3 오류가 발생했는데, 타입 가드를 추가해 해결하고 밀린 작업은 DLQ Redrive로 복구했습니다."

#### `p.19` ▶ [영상 ③] 실증 시연 ③ : SQS 3큐 · Lambda 동시성 4+4 · 다국어 채점 & DynamoDB (52초)
> 재생 파일: [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) *(51.5s)*
- **보이스오버**:
  - *(0~18초 SQS & Lambda 콘솔)* "SQS 콘솔에서 `python`, `javascript`, `dlq` 3개 큐가 분리된 모습과, Python·Node.js Lambda 트리거에 각각 **`최대 동시성: 4`**가 설정되고 성공률 `100%`가 찍힌 실제 콘솔입니다." *(Space 1초 정지 후 `최대 동시성: 4` 강조)*
  - *(19~36초 웹 다국어 채점)* "이제 웹 사이트로 돌아와 Python과 JavaScript 정답 코드를 연달아 제출하면, 큐를 거쳐 각각 `67ms`, `235ms` 만에 `ACCEPTED` 판정이 나옵니다."
  - *(37~52초 DynamoDB)* "방금 제출한 채점 결과가 **DynamoDB `Explore items`** 테이블에 `language`, `status=ACCEPTED`, 그리고 RDS 동기화 여부를 뜻하는 `rds_synced` 필드까지 그대로 저장된 것을 확인할 수 있습니다."

---

### STEP 04 · 장애 복원 · 보안 자동화 · 관측 & 알림 (`09:20` ~ `13:00`)

#### `p.20` STEP 04 위치 확인 : 장애 복원 · 보안 자동화 · 관측/알림 (10초)
- **키워드**: `DLQ & RDS 장애 복원` · `3중 샌드박스 · SOAR` · `CloudWatch → SNS → Gmail`
- **멘트**: "마지막 STEP 04는 장애 복원, 보안 자동화, 그리고 실시간 관제 폐루프 구조입니다."

#### `p.21` 11. 장애 복원 ① : 실패 작업 격리(DLQ) & Redrive(재투입 복구) (25초)
- **키워드**: `maxReceiveCount=2` · `DLQ 격리 + SYSTEM_ERROR` · `Redrive 재투입 복구`
- **멘트**: "채점이 2회 연속 실패(`maxReceiveCount=2`)하면 무한 재시도로 큐를 막지 않고 즉시 **DLQ로 격리**해 `SYSTEM_ERROR`로 종결합니다. 원인 해결 후 `Redrive`를 실행하면 격리된 메시지가 본 큐로 되돌아가 정상 `ACCEPTED`로 복구됩니다."

#### `p.22` 12. 장애 복원 ② : RDS 장애 시 Degraded Mode(임시 우회) 무중단 채점 (40초)
- **키워드**: `Circuit Breaker OPEN(25s)` · `TTLCache + DynamoDB 우회` · `복구 시 rds_synced=false 자동 동기화`
- **멘트**: "핵심 구조인 **RDS 무중단 장애 복원**입니다. MySQL에 장애가 나면 **Circuit Breaker**가 25초간 `OPEN`되어 DB 타임아웃 연쇄 마비를 막고, 즉시 **TTLCache와 DynamoDB 우회 모드(Degraded Mode)**로 전환합니다. 덕분에 **DB가 죽어 있어도 코드 제출과 채점이 끊기지 않고 통과**하며, RDS 복구 시 백그라운드 워커가 미반영(`rds_synced=false`) 이력을 자동 동기화합니다."

#### `p.23` 13. 3중 보안 샌드박스 & SOAR(보안 위반 자동 차단) (35초)
- **키워드**: `1차 AST · 2차 rlimit · 3차 격리` · `3회 누적 → EventBridge → SOAR Lambda` · `DynamoDB 60초 쿨다운 403`
- **멘트**: "악성 코드는 Lambda 안의 **1차 AST 구문 차단, 2차 OS 리소스 제한, 3차 격리 서브프로세스**로 막고, 같은 사용자가 `SECURITY_BLOCKED`를 **3회 누적**하면 EventBridge가 `SOAR Lambda`를 실행해 DynamoDB 차단 목록에 올립니다. 4번째 요청부터는 60초 쿨다운 동안 입구에서 `403`으로 자동 차단합니다."

#### `p.24` 14. 운영 기능 : 공유 Rate Limit(429) & 출제 자동 검증 (15초 · *단축 시 10초*)
- **키워드**: `다중 EC2 공유 Rate Limit(429)` · `Workflow Lambda 출제 자동 검증`
- **멘트**: "다중 EC2가 **DynamoDB 공유 카운터**로 분당 20회 제한(`429`)을 맞추고, 새 문제는 Workflow Lambda 자동 검증을 통과해야만 공개됩니다."

#### `p.25` 15. 관측성 ① : CloudWatch 통합 대시보드 & Logs Insights 실시간 분석 (15초)
- **키워드**: `CloudWatch 통합 대시보드` · `Logs Insights 실시간 분포 집계`
- **멘트**: "EC2 CPU부터 Lambda 제출·정답·TLE·보안차단까지 **CloudWatch 단일 대시보드**로 관제하고, `Logs Insights`로 최근 분포를 즉시 집계합니다."

#### `p.26` 15. 관측성 ② : 보안 위반 1건 발생 → CloudWatch 경보 → SNS Gmail 수신 (20초)
- **키워드**: `MetricFilter >= 1` · `OK → ALARM` · `SNS → Gmail 실시간 수신`
- **멘트**: "보안 차단 로그가 단 1건만 잡혀도 CloudWatch Alarm이 `ALARM`으로 전환되어 **SNS를 통해 관리자 Gmail로 즉시 경보 메일**이 발송됩니다."

#### `p.27` 16. IaC(코드형 인프라) · 비밀키 분리 · 운영 최적화 (20초)
- **키워드**: `CFN 2-스택 + S3 수명주기` · `단위 테스트 34/34` · `백 데이터 · 멀티 데모 계정(is_admin)`
- **멘트**: "17개 서비스 전체를 CloudFormation 2-스택과 S3 수명주기·단일 NAT로 최적화했고, 백 데이터 적재·`is_admin` 권한 분리·테스트 **34/34 통과**까지 마쳤습니다. 마지막 STEP 04 실증 영상 보시겠습니다."

#### `p.28` ▶ [영상 ④] 실증 시연 ④ : 대회/표절 · RDS 25초 장애 복구 · SOAR · CloudWatch & Gmail (33초)
> 재생 파일: [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) *(32.7s)*
- **보이스오버**:
  - *(0~12초 백데이터 & RDS 장애)* "사전 적재해 둔 **실시간 ICPC 대회 스코어보드와 P1 표절 100% 탐지** 화면에 이어, **RDS 25초 장애(`Degraded Mode`)를 발생시켜도 채점이 정상 통과하고 복구 시 자동 동기화**되는 모습입니다."
  - *(13~23초 보안 차단 & CW)* "`os.system` 악성코드를 제출해 `SECURITY_BLOCKED`가 기록되면, **CloudWatch 대시보드와 경보가 즉시 `ALARM` 상태로 전환**됩니다."
  - *(24~33초 Gmail)* "마지막으로 **제 실제 Gmail 수신함에 `ALARM: online-judge-security-blocked` 경보 메일이 즉시 도착해 열람되는 화면**까지 확인하실 수 있습니다." *(Space 1초 정지 강조)*

---

### 마무리 & Q&A (`12:43` ~ `13:00`+)

#### `p.29` Thank you! (15초)
- **멘트**: "정리하면 이 프로젝트는 단순 채점 앱이 아니라 **경계 보안·다중 분산·비동기 격리·무중단 장애 복원·자동 관제 알림**을 CloudFormation으로 완결한 AWS 클라우드 아키텍처입니다. 감사합니다. 질문 받겠습니다."

---

## 3. 아키텍처 중심 심화 Q&A 16선 *(질의응답 집중 대비)*

> **발표장 활용 팁**: 교수님이 특정 계층을 물으시면, 하단 마우스 호버 툴바(`STEP 1~4 영상`) 또는 `#페이지번호`로 해당 구조 장표·콘솔 영상을 띄우면서 설명하세요.

---

### A. 네트워크 · 경계 보안

#### 1. Q. 왜 CloudFront 대신 API Gateway(HTTP API)를 썼나요?
- **핵심 결론**: Learner Lab에서 `CloudFront` 배포 생성이 IAM으로 차단되어 있어, 커스텀 도메인 없이 관리형 HTTPS·Rate Limit·비밀 헤더 주입을 동시에 만족하는 최적의 대체재가 `API Gateway HTTP API`였습니다.
- **상세 기술 설명**:
  - 배포 전 AWS CLI로 권한을 점검했을 때 CloudFront와 Route 53 도메인 생성이 막혀 있었습니다.
  - `API Gateway HTTP API`는 별도 인증서 발급 없이 `*.execute-api.us-east-1.amazonaws.com` 형태의 TLS(HTTPS) 엔드포인트를 즉시 제공하고, Route 매핑 시 요청 헤더에 `X-Origin-Verify` 비밀 토큰을 자동 삽입해 백엔드 ALB로 전달할 수 있습니다.
  - 또한 API Gateway 자체 스테이지 Throttling(`RateLimit`·`BurstLimit`)으로 1차 유량 제어까지 수행합니다.
- **꼬리 질문 대비 (CloudFront와 차이점)**: 정적 UI(`index.html`) 엣지 캐싱은 빠지지만, 우리 트래픽의 핵심인 코드 제출·폴링 API는 동적 요청이므로 API Gateway가 실용적이며, 상용 계정 이관 시 앞단에 `CloudFront + ACM + Edge WAF`를 그대로 얹으면 즉시 전환됩니다.
- **참고**: `p.4`, `p.9`, `STEP 2 영상(#13)`

#### 2. Q. API Gateway → ALB 구간이 HTTP 평문인데 중간에 비밀 헤더(`X-Origin-Verify`)가 탈취될 수 있지 않나요?
- **핵심 결론**: AWS 내부 백본 네트워크를 경유하고 `Secrets Manager`로 토큰을 관리해 외부 노출을 차단했으며, HTTPS 미적용은 Learner Lab의 ACM/커스텀 도메인 불가 제약 때문입니다.
- **상세 기술 설명**:
  - ALB에 443 HTTPS 리스너를 붙이려면 보유 도메인과 Route 53/ACM 검증이 필요하지만 실습실 계정에서는 도메인 발급이 제한됩니다.
  - 대신 `API Gateway` → `ALB` 통신은 퍼블릭 인터넷이 아니라 AWS 리전 내부 네트워크를 타고, 비밀 헤더 값은 코드나 평문 템플릿에 하드코딩하지 않고 `AWS Secrets Manager`에서 참조·배포하며 ALB 리스너 규칙으로 헤더 미일치 시 `403`을 강제합니다.
- **꼬리 질문 대비**: 실무 환경이라면 Route 53 도메인 + ACM 무료 TLS 인증서를 ALB에 붙여 **End-to-End HTTPS(mTLS 또는 Origin Verify + HTTPS)**로 1줄 수정으로 강화할 수 있습니다.
- **참고**: `p.4`, `p.9`

#### 3. Q. WAF에서 `/api/submit` 경로를 SQLi 규칙 예외로 두면, 그 API로 SQL Injection 공격이 들어오지 않나요?
- **핵심 결론**: 코드 제출 본문에는 SQL 키워드와 따옴표가 정상 데이터로 포함돼 WAF 오탐이 필수적으로 발생하므로, **WAF 책임**과 **백엔드 DB 보안(파라미터 바인딩)** 책임을 명확히 분리했습니다.
- **상세 기술 설명**:
  - 사용자가 `"SELECT * FROM ..."`을 출력하거나 파이썬 문자열 `"' OR '1'='1'"`을 다루는 알고리즘 코드를 제출하면 WAF SQLi 시그니처에 무조건 걸려 정상 채점이 막힙니다.
  - 그래서 WAF는 일반 조회 API(`/api/problems?id=...` 등)의 쿼리/바디 공격과 IP Rate Limit(`1,500/60s`)을 막고, `/api/submit` 본문은 **Pydantic 스키마 타입 검증 + 100% SQL 파라미터 바인딩(Prepared Statement)**으로 처리해 소스코드를 단순 문자열 데이터로만 INSERT하므로 DB 인젝션이 원천 불가능합니다.
  - 소스코드 자체의 악성 행위는 뒤이어 Lambda 3중 샌드박스가 검사합니다.
- **참고**: `p.10`, `p.23`, `STEP 2 영상(#13)`

---

### B. 서버리스 · 격리 샌드박스 · 큐

#### 4. Q. 채점 환경으로 ECS Fargate나 Docker 컨테이너가 아니라 Lambda(Python/Node.js)를 선택한 이유는 무엇인가요?
- **핵심 결론**: Learner Lab 제약·콜드스타트·운영 복잡도 대비 **MicroVM(Firecracker) 기반 강력한 VM 수준 격리와 `SQS MaximumConcurrency` 제어**가 가장 깔끔하고 경제적이었기 때문입니다.
- **상세 기술 설명**:
  - EC2 위 Docker-in-Docker는 권한 상승(Container Escape) 시 호스트 웹 서버까지 위험해지고, ECS/Fargate는 상시 태스크 비용 + ECR 이미지 빌드 제약 + 수십 초 스케일링 지연이 큽니다.
  - 반면 AWS Lambda는 요청마다 독립적인 **Firecracker microVM** 위에서 실행되어 커널/파일시스템 수준 격리가 기본적으로 제공되며, 유휴 시간 비용이 `0`원이고 `MaximumConcurrency`로 동시 실행 개수를 정확히 자를 수 있습니다.
- **꼬리 질문 대비 (한계점)**: C/C++이나 Java처럼 별도 컴파일러 바이너리가 필요한 언어로 확장할 때는 Lambda 250MB 레이어 한계를 넘기므로, 상용 환경에서는 **ECR 컨테이너 이미지 기반 Lambda** 또는 **Fargate Spot 워커**로 확장하는 것이 정석입니다.
- **참고**: `p.3`, `p.15`, `p.17`

#### 5. Q. 왜 채점 Lambda를 VPC 내부에 넣지 않고 VPC 밖(Non-VPC)에 두었나요?
- **핵심 결론**: **① 보안 격리 극대화(내부망 RDS·EC2 접근 원천 차단)**와 **② VPC ENI 연결 지연/IP 고갈 제거**라는 두 가지 설계 이점을 동시에 얻기 위해서입니다.
- **상세 기술 설명**:
  - 만약 Lambda를 VPC Private Subnet에 넣으면, 혹시라도 3중 샌드박스를 뚫은 악성 코드가 **같은 VPC 내부 대역(Isolated RDS, EC2, 내부 메타데이터)**에 네트워크 패킷을 보낼 가능성이 열립니다.
  - Non-VPC Lambda는 애초에 우리 VPC ENI가 없어 RDS의 Private IP에 라우팅 경로 자체가 존재하지 않습니다.
  - 대신 채점 결과 저장과 테스트케이스 읽기만 IAM 역할 권한으로 **DynamoDB와 S3** API를 호출하도록 분리했습니다.
- **꼬리 질문 대비**: Lambda가 RDS에 직접 못 쓰는 대신 DynamoDB에 먼저 기록하고, EC2가 이를 읽어 RDS에 동기화하는 비동기 최종 일관성 구조를 택했습니다.
- **참고**: `p.3`, `p.8`, `p.16`

#### 6. Q. Lambda 내부 3중 샌드박스(AST·rlimit·Subprocess)는 구체적으로 어떻게 동작하며, 우회 가능성은 어떻게 막나요?
- **핵심 결론**: **정적 구문 검사(AST) → OS 커널 자원 한도(`resource.setrlimit`) → 환경변수 격리 Subprocess → Firecracker VM + Non-VPC(네트워크/IAM 방어)**의 다층 방어(Defense-in-Depth)입니다.
- **상세 기술 설명** (`judge/sandbox.py`, `judge_js/sandbox.js`):
  1. **Layer 1 (AST 정적 검사)**: Python 코드를 실행 전에 `ast.parse`로 파싱해 `FORBIDDEN_BUILTINS`(`eval`, `exec`, `open`, `__import__` 등) 및 `FORBIDDEN_ATTRS`(`__subclasses__`, `__globals__` 같은 던더 탈출 경로)가 있으면 즉시 실행 거부하고 `SECURITY_BLOCKED`를 반환합니다.
  2. **Layer 2 (OS Resource Limit)**: 자식 프로세스 `preexec_fn`에서 `RLIMIT_CPU`, `RLIMIT_FSIZE`(1MB), `RLIMIT_AS`(256MB), `RLIMIT_NPROC`(32)을 걸어 메모리 폭탄·포크 폭탄·디스크 채우기를 커널 수준에서 강제 종료시킵니다.
  3. **Layer 3 (격리 Subprocess & Clean Env)**: `env=SAFE_ENV`로 AWS 자격증명(`AWS_ACCESS_KEY_ID`, `AWS_SESSION_TOKEN` 등)을 완전히 비운 상태에서 임시 디렉터리로 실행하므로, 설령 AST를 우회해 난독화된 코드가 실행되더라도 **AWS IAM 토큰을 탈취하거나 RDS에 접근할 수 없습니다.**
  4. **폐루프 차단(SOAR)**: 차단 이력이 3회 누적되면 EventBridge가 `soar_handler.py`를 트리거해 DynamoDB 쿨다운으로 4번째 요청부터 입구에서 `403` 차단합니다.
- **참고**: `p.23`, `STEP 4 영상(#28)`

#### 7. Q. 왜 Lambda 동시성을 `4 + 4 + 2`로 쪼갰고, SQS Standard 큐 중복 전달 시 2번 채점되면 어떻게 되나요?
- **핵심 결론**: 계정 전체 한도 `10`개를 **Bulkhead 패턴(`4+4+2`)으로 격리해 제어/실시간 슬롯 기아를 막았고**, 중복 전달은 **DynamoDB 조건부 쓰기(`ConditionExpression`)로 멱등성**을 보장합니다.
- **상세 기술 설명**:
  - Learner Lab 계정의 동시 실행 한도가 10개이기 때문에 `MaximumConcurrency: 4`(Python SQS) + `MaximumConcurrency: 4`(JS SQS)를 걸어, Python 대량 채점이 들어와도 JS 큐, `Run`, `Workflow`, `SOAR`용 **2슬롯이 항상 보장**됩니다.
  - SQS Standard는 성능을 얻는 대신 *At-least-once(최소 1회)* 전달이므로 같은 메시지가 2번 올 수 있습니다.
  - 이를 방어하기 위해 `backend/store.py`와 Lambda가 DynamoDB 결과를 쓸 때 **`ConditionExpression="#st = :pending"`** 조건을 걸어 첫 번째 완료 건만 상태를 확정하고, 이후 중복 메시지는 조용히 무시해 리더보드·점수·SNS 경보가 중복되지 않게 했습니다.
- **참고**: `p.15`, `p.16`, `STEP 3 영상(#19)`

#### 8. Q. SQS FIFO 큐 대신 Standard 큐를 사용한 이유는 무엇인가요?
- **핵심 결론**: 코드 채점 작업은 제출 간 엄격한 선후 순서가 필요 없고, **제출 단위 독립 처리 + DynamoDB 조건부 멱등성**으로 충분히 정합성을 지킬 수 있어 비용이 저렴하고 처리량 제약이 없는 `Standard` 큐를 택했습니다.
- **상세 기술 설명**:
  - `A` 유저의 제출이 `B` 유저의 제출보다 반드시 먼저 끝날 필요가 없습니다. 오히려 무거운 문제가 앞에 있을 때 뒤의 가벼운 문제가 먼저 끝나는 편이 체감 대기 시간이 짧습니다.
  - 또한 `Standard` 큐는 `FIFO` 대비 메시징 비용과 TPS 병목이 적고, 혹시 생기는 중복 전달만 7번 질문의 멱등성 조건(`#st = :pending`)으로 안전하게 흡수했습니다.
- **참고**: `p.15`, `p.16`

---

### C. DB · 정합성 · 확장성 · 장애 격리

#### 9. Q. DynamoDB와 RDS MySQL 두 개 DB를 함께 쓰는 이유가 뭔가요? 하나로 통일하면 안 되나요?
- **핵심 결론**: **실시간 쓰기 경합/네트워크 격리(DynamoDB)**와 **대회 스코어보드·표절쌍·관계형 통계 조회(RDS MySQL)**의 역할이 다르고, 이 이중 구조 덕분에 **RDS 장애 시에도 무중단 채점(Degraded Mode)**이 가능해집니다.
- **상세 기술 설명**:
  - **DynamoDB (`online-judge-submissions`)**: Non-VPC Lambda가 RDS 접속 없이 초저지연으로 판정 결과(`ACCEPTED`/`WA`/`TLE`)를 쓰고, 다중 EC2 간 **공유 Rate Limit**과 **SOAR 차단 쿨다운** 카운터를 유지합니다(24시간 TTL 자동 만료).
  - **RDS MySQL**: 사용자 계정, 문제 메타데이터, 제출 이력 조인, **ICPC 실시간 대회 순위(패널티 +20분)**, **표절 탐지 쌍**처럼 SQL 조인과 정렬이 필요한 영구 데이터를 담당합니다.
  - **정합성 동기화**: 채점 완료 시 EC2가 DynamoDB에서 `rds_synced=false` 항목을 읽어 RDS에 반영하며 `ConditionExpression`으로 중복 반영을 막습니다.
- **꼬리 질문 대비**: 단일 DynamoDB만 쓰면 복잡한 ICPC 패널티·리더보드 조인이 어렵고, 단일 RDS만 쓰면 Non-VPC Lambda가 쓸 수 없고 RDS 장애 시 서비스 전체가 마비됩니다.
- **참고**: `p.16`, `p.22`, `p.24`, `STEP 3·4 영상(#19, #28)`

#### 10. Q. RDS 장애(Degraded Mode) 중에 채점은 된다고 했는데, 동기화되기 전에 EC2까지 죽으면 데이터가 유실되지 않나요?
- **핵심 결론**: **유실되지 않습니다.** 판정의 정본(Source of Truth)은 이미 다중 AZ 관리형 서비스인 **DynamoDB와 S3**에 영구 기록된 뒤에야 완료 처리되기 때문입니다.
- **상세 기술 설명**:
  - RDS가 죽어 Circuit Breaker(`OPEN`, 25초)가 동작하더라도, EC2의 메모리에만 결과를 들고 있는 것이 아니라 **SQS → Lambda → DynamoDB(`rds_synced=false`) & S3 감사로그** 파이프라인은 RDS와 완전히 무관하게 100% 정상 동작합니다.
  - 따라서 그 순간 특정 EC2 한 대가 죽거나 재시작되어도, 살아남은 다른 AZ의 EC2(또는 ASG가 새로 띄운 EC2)가 RDS 복구 시점에 DynamoDB의 `rds_synced=false` 미반영 항목들을 스캔해 RDS에 다시 동기화합니다.
- **참고**: `p.22`, `STEP 4 영상(#28)`

#### 11. Q. RDS를 Single-AZ(1대)로 쓰면서 왜 DB 서브넷 그룹은 2개 AZ에 만들었나요?
- **핵심 결론**: AWS RDS 서비스 API 규격상 **`AWS::RDS::DBSubnetGroup`은 최소 2개 이상의 서로 다른 가용영역을 반드시 요구**하기 때문이며, 실습실 비용 통제를 위해 인스턴스만 `MultiAZ: false`로 두었습니다.
- **상세 기술 설명**:
  - `infra/01-network.yaml`에서 `1a`, `1b` 두 가용영역에 Isolated DB 서브넷을 생성하고, `02-platform.yaml`에서 이를 `DBSubnetGroup`으로 묶어 연결했습니다.
  - `MultiAZ: true`로 전환하면 복제용 Standby 비용이 2배로 증가하므로 개발·발표 환경에서는 `MultiAZ: false`로 유지하되, 네트워크 구조 자체는 언제든 파라미터 1줄로 Multi-AZ 고가용성 전환이 가능하게 준비해 두었습니다.
- **참고**: `p.4`, `p.8`

#### 12. Q. Auto Scaling으로 EC2가 6대까지 늘어나면 소형 RDS(`db.t3.micro`, 최대 연결 66개)가 버틸 수 있나요?
- **핵심 결론**: **EC2 인스턴스당 커넥션 풀을 `8개`로 엄격히 제한(`6 × 8 = 48 < 66`)**하고, 그 이상 몰리는 순간 부하는 **동시 요청 64건 Load Shedding(`503`)과 Circuit Breaker**로 DB 앞단에서 차단했습니다.
- **상세 기술 설명**:
  - `AutoScalingGroup` 상한을 6대로 묶어둔 이유 자체가 RDS 보호입니다. 무제한으로 EC2가 20~30대로 늘어나면 DB 커넥션 고갈로 전체 서비스가 뻗는 전형적인 Cascading Failure가 발생합니다.
  - 운영 중인 EC2가 최대치인 6대에 도달해도 DB 연결은 최대 `48`개까지만 점유하므로 관리자/동기화 여유 연결 `18`개가 항상 남아 DB 안정성을 보장합니다.
- **참고**: `p.4`, `p.12`

#### 13. Q. 사용자가 코드를 제출하고 결과를 보기 전에 브라우저 창을 닫아버리면 RDS에 저장이 안 되나요?
- **핵심 결론**: **저장됩니다.** 프론트엔드 폴링이 끊기더라도 백엔드 백그라운드 Reconcile 스레드와 `rds_synced=false` 스캔이 비동기로 RDS 반영을 완료합니다.
- **상세 기술 설명**:
  - 화면 폴링(`/api/submissions/{id}`)은 단순히 진행 상태를 유저에게 보여줄 뿐, 실제 채점은 SQS → Lambda가 독립적으로 끝내고 DynamoDB에 영구 저장합니다.
  - EC2 서버 내부에서 주기적으로 미동기화(`rds_synced=false`) 항목을 수거해 RDS에 반영하므로 브라우저를 닫고 나중에 다시 들어와도 채점 결과가 그대로 남아 있습니다.
- **참고**: `p.16`, `p.22`

---

### D. IaC · 운영 · 비용 · 실무 전환

#### 14. Q. CloudFormation 템플릿을 굳이 `01-network.yaml`과 `02-platform.yaml` 2개 스택으로 나눈 이유는 무엇인가요?
- **핵심 결론**: **① 변경 주기 분리(Life-cycle Separation)**와 **② 배포 순환 의존 제거 및 데이터/버킷 안전 보호** 때문입니다.
- **상세 기술 설명**:
  - **스택 1 (`01-network.yaml`)**: 거의 바뀌지 않는 기반 인프라(VPC, 6개 서브넷, NAT, Gateway Endpoint, 보안 그룹, 버전 관리 S3 Assets 버킷)를 생성하고 출력값을 `Export`합니다.
  - **스택 2 (`02-platform.yaml`)**: `!ImportValue`로 네트워크를 가져다 쓰면서 자주 바뀌는 앱 계층(API Gateway, WAF, ALB, EC2 ASG, SQS, Lambda, RDS, CloudWatch)만 배포합니다.
  - 이렇게 나누면 애플리케이션/Lambda 코드를 수정해 스택 2를 밀고 다시 띄워도 VPC IP 대역과 S3 자산 버킷은 그대로 유지되어 훨씬 빠르고 안전하게 배포·롤백할 수 있습니다.
- **참고**: `p.5`, `p.27`, `STEP 1 영상(#6)`

#### 15. Q. 실습실 환경에서 AWS 비용 폭탄은 어떻게 막았나요? 실제 비용 최적화 포인트는 뭔가요?
- **핵심 결론**: **① 무료 VPC Gateway Endpoint(S3·DDB) ② S3 수명주기 30일/1일 ③ DynamoDB On-Demand + 24h TTL ④ 단일 NAT(`ENV=dev`) & `teardown.sh` 원클릭 삭제** 4단계로 통제했습니다.
- **상세 기술 설명**:
  - Private Subnet의 EC2가 S3나 DynamoDB를 호출할 때 NAT Gateway를 통과하면 GB당 데이터 처리 요금이 청구되지만, **VPC Gateway Endpoint**는 AWS에서 **완전 무료**로 제공되며 직결 라우팅됩니다.
  - S3 버킷에는 수명주기 정책을 걸어 임시 채점 작업·결과 파일은 **1일 후 자동 만료**, 감사로그는 **30일 후 만료**시켜 스토리지 누적을 막았습니다.
  - DynamoDB는 유휴 비용 없는 On-Demand 과금 + 24시간 TTL 자동 삭제를 썼고, 개발·테스트 시에는 `ENV=dev` 파라미터로 NAT Gateway를 1개만 생성하며 시연 종료 후에는 `scripts/teardown.sh`로 전 리소스를 깨끗이 삭제합니다.
- **참고**: `p.8`, `p.27`

#### 16. Q. 이 시스템을 제약 없는 상용(실무) AWS 계정으로 옮긴다면 무엇을 가장 먼저 고도화하겠나요?
- **핵심 결론**: **① CloudFront + Edge WAF + 전 구간 HTTPS ② RDS Multi-AZ + RDS Proxy ③ ECR 컨테이너 Lambda/Fargate 다국어 확장 ④ 최소 권한 세분화 IAM & KMS CMK** 순으로 고도화하겠습니다.
- **상세 기술 설명**:
  1. **Edge & TLS**: `CloudFront + ACM + Edge WAF`로 정적 프론트엔드를 글로벌 엣지 캐싱하고, `CloudFront → ALB` 구간도 ACM 443 HTTPS로 전 구간 암호화합니다.
  2. **DB 고가용성**: RDS를 `Multi-AZ`로 전환해 자동 장애 조치를 활성화하고, 앞단에 **RDS Proxy**를 두어 ASG 확장 시 수백 개의 EC2 연결도 풀링합니다.
  3. **런타임 확장**: Lambda `Container Image(ECR)` 또는 Fargate Spot으로 C/C++·Java·Go 컴파일 언어를 지원합니다.
  4. **보안·권한 고도화**: 단일 `LabRole` 대신 서비스별 최소 권한 IAM Role(`EC2 Role`, `Python Judge Role`, `SOAR Role` 등)을 엄격히 분리하고 고객 관리형 `KMS CMK` 암호화를 적용합니다.
- **참고**: `p.4`, `p.27`

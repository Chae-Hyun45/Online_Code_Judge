# Online Code Judge 13분 실전 발표 대본 & 심화 Q&A 16선 (`Online_Code_Judge_발표용.html` 기준)

> **기준 파일**: [Online_Code_Judge_발표용.html](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표용.html) (**총 `29`장** = 본 슬라이드 25장 + STEP 1~4 실증 영상 4장, `docs/videos/` 동반)  
> **목표 시간**: **약 13분** (슬라이드 구조 설명 `약 10~11분` + AWS 콘솔·Gmail 영상 4편 `2분 43초`) + **질의응답 `3분+`** *(총 15~16분)*  
> **교수님 핵심 기준 반영**: **프로젝트 구조(격리·보안·분산·복원·관측)** 중심 · 백 데이터 사전 적재([seed_demo_data.py](file:///Users/hun/Online_Code_Judge/scripts/seed_demo_data.py)) · **실제 AWS Management Console(관리 콘솔) + Gmail** 화면 실증 · 단위 테스트 `34/34` 통과 · 멀티 데모 계정(`is_admin` 관리자 권한 분리)  
> **제출용 PDF**: [Online_Code_Judge_발표자료.pdf](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표자료.pdf) (25장) · **상세 20분 풀 버전**: [PRESENTATION_SCRIPT.md](file:///Users/hun/Online_Code_Judge/docs/PRESENTATION_SCRIPT.md)

---

## 0. 발표장 실행 · 단축키 · 핵심 줄임용어 치트시트

1. Chrome 또는 Safari로 [Online_Code_Judge_발표용.html](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표용.html) 열기 (`docs/videos/` 폴더가 같은 경로에 있어야 영상 재생).
2. **`F`** 키로 전체화면 진입 (배포 URL은 재배포 환경에 맞게 유연하게 갱신되므로 발표 자료에서 분리함 · 공유 시 단축 URL 또는 채팅창 활용).

| 단축키 | 동작 |
| :--- | :--- |
| **`→`** / **`←`** (`PageDown`/`PageUp`) | 다음 / 이전 슬라이드 (**영상 슬라이드 진입 시 자동 재생**, 이탈 시 자동 정지) |
| **`Space`** | 영상 슬라이드: **재생 / 일시정지** · 일반 슬라이드: **다음 슬라이드** |
| **`R`** | 현재 영상 **처음(0초)부터 다시 재생** |
| **`G`** | **33초 통합 요약 영상**([00_full_demo.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/00_full_demo.mp4), `33.2s`) 팝업 열기/닫기 (`Esc` 닫기) |
| **하단 호버 툴바** | 마우스를 아래에 대면 `STEP 1 영상`~`STEP 4 영상` 즉시 점프 (Q&A 증거 제시용) |

### 핵심 줄임용어(약어) 한눈에 보기 *(발표·Q&A 즉시 참고)*
| 약어 | 풀네임 & 의미 | 약어 | 풀네임 & 의미 |
| :--- | :--- | :--- | :--- |
| **VPC** | Virtual Private Cloud (가상 사설망) | **IAM** | Identity and Access Management (권한 관리) |
| **WAF / SQLi** | Web Application Firewall (웹 방화벽) / SQL Injection | **ASG / TG** | Auto Scaling Group (자동 확장) / Target Group (대상 그룹) |
| **ALB** | Application Load Balancer (애플리케이션 트래픽 분산기) | **AZ / NAT** | Availability Zone (가용영역) / Network Address Translation |
| **SQS / DLQ** | Simple Queue Service (비동기 큐) / Dead-Letter Queue (실패 격리 큐) | **RDS / DDB** | Relational Database Service (관계형 DB) / DynamoDB |
| **SOAR** | Security Orchestration, Automation & Response (보안 자동 대응) | **AST** | Abstract Syntax Tree (추상 구문 트리) |
| **CW / SNS** | CloudWatch (통합 관제) / Simple Notification Service (실시간 알림) | **IaC / CFN** | Infrastructure as Code (코드형 인프라) / CloudFormation |
| **TTL / ENI** | Time To Live (자동 만료 시간) / Elastic Network Interface | **ACM / KMS** | AWS Certificate Manager (인증서) / Key Management Service (키 관리) |

---

## 1. 13분 전체 타임라인 (`p.1` ~ `p.29`)

> **진행 리듬**: 각 STEP 슬라이드로 *"왜 이 구조로 설계했는지"* 먼저 설명하고, 각 STEP 끝(`p.6`, `p.13`, `p.19`, `p.28`)에서 실제 AWS Management Console(관리 콘솔) 영상으로 바로 증명하는 **4사이클(`아키텍처 설명 → 콘솔 실증`)** 구조입니다.

| 구간 | 페이지 | 핵심 내용 & 삽입 영상 | 배정 시간 | 누적 |
| :--- | :---: | :--- | :---: | :---: |
| **도입** | `p.1` ~ `p.2` | 핵심 설계 목표 + 4단계 아키텍처 흐름 | 0분 45초 | `00:45` |
| **STEP 01** | `p.3` ~ `p.5` | 실행 계층 분리 설계 · 운영 거버넌스 최적화 조합 · 전체 AWS 아키텍처 | 1분 50초 | `02:35` |
| **▶ 영상 ①** | **`p.6`** | [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) (**CFN 2-스택 · VPC 3계층 · Secrets · 웹앱**) | **0분 35초** *(35.2s)* | **`03:10`** |
| **STEP 02** | `p.7` ~ `p.12` | VPC 3계층 · ALB 403 경계 차단 · WAFv2 방어 · ALB 50:50 · ASG 2→6대 | 2분 25초 | `05:35` |
| **▶ 영상 ②** | **`p.13`** | [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) (**WAF SQLi 403 · ALB 50:50 · TG 2/2 Healthy · ASG**) | **0분 43초** *(43.2s)* | **`06:18`** |
| **STEP 03** | `p.14` ~ `p.18` | SQS 큐 분리 + Lambda `4+4+2` 격벽 · DDB 기록 · 다국어 100% · 런타임 정밀 검증 | 1분 55초 | `08:13` |
| **▶ 영상 ③** | **`p.19`** | [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) (**SQS 3큐 · Lambda 동시성 4+4 · 채점 · DDB 기록**) | **0분 52초** *(51.5s)* | **`09:05`** |
| **STEP 04** | `p.20` ~ `p.27` | DLQ Redrive · RDS 연속 채점 모드 · 3중 샌드박스/SOAR · 운영 · CW/SNS Gmail · IaC | 3분 05초 | `12:10` |
| **▶ 영상 ④** | **`p.28`** | [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) (**대회/표절 · RDS 연속 모드 복구 · SOAR · CW · Gmail**) | **0분 33초** *(32.7s)* | **`12:43`** |
| **마무리** | `p.29` | 아키텍처 핵심 요약 + Q&A 시작 | 0분 17초 | **`13:00`** |
| **질의응답** | (전체/툴바) | 교수님 Q&A (**아래 심화 16선** + 해당 슬라이드/영상 점프) | **3분+** | **`16:00+`** |

> **시간 조절 가이드 (10~15분 맞춤)**:
> - **여유 있을 때 (`13~14분`)**: 대본 그대로 또박또박 설명하고, 영상 4편 핵심 콘솔 수치(`BLOCK`, `2/2 Healthy`, `최대 동시성: 4`, `ALARM`)마다 `Space`로 1~2초 멈춰서 짚어줍니다.
> - **빠르게 11분 내 끝낼 때 (`p.14` 진입 시 `06:20` 초과)**: `p.18`(런타임 검증)과 `p.24`(운영 기능)를 각 한 문장(10초)으로 요약하고, **STEP 04(DLQ·RDS 연속 채점·SOAR·SNS)와 영상 ④** 비중을 유지합니다.
> - **요약 모드 (`1분 내 마무리 필요 시`)**: 어느 페이지에서든 **`G`** 키로 `33초` 통합 요약 영상([00_full_demo.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/00_full_demo.mp4))으로 핵심 콘솔을 한 번에 보여줍니다.

---

## 2. 슬라이드별 실전 큐카드 & 대본 (`p.1` ~ `p.29`)

### 도입 (`00:00` ~ `00:45`)

#### `p.1` 표지 (15초)
- **키워드**: `코드 실행 계층 격리` · `AWS(아마존 웹 서비스) 17개 서비스 4계층`
- **멘트**: "안녕하세요, `AWS 격리 샌드박스 기반 온라인 코드 채점 시스템`을 발표할 김채현입니다. 오늘은 화면 기능보다 **제출 코드를 네트워크·서버·실행 계층에서 어떻게 격리하고, DB(데이터베이스) 점검이나 보안 이벤트 중에도 중단 없이 동작하게 설계했는지** AWS 구조와 콘솔 영상 중심으로 설명드리겠습니다."

#### `p.2` 목차 : 오늘 살펴볼 4가지 흐름 (20초)
- **키워드**: `① 실행 분리 & 설계` → `② 경계 보안 & 다중 분산` → `③ 비동기 큐 & 격리 채점` → `④ 장애 복원 & 보안·알림`
- **멘트**: "발표는 코드 제출 시 AWS 내부에서 흐르는 4단계 순서로 진행합니다. 실행 분리 배경, 경계 보안과 다중 분산, 비동기 큐 기반 채점, 마지막으로 장애 복원과 보안·알림 폐루프까지 보고, 각 단계 끝마다 **실제 AWS 관리 콘솔 영상 4편**으로 동작을 확인하겠습니다."

---

### STEP 01 · 설계 배경 & 전체 아키텍처 (`00:45` ~ `03:10`)

#### `p.3` 1. 왜 '실행 환경'을 웹 서버(EC2)에서 분리했나? (35초)
- **키워드**: `EC2(가상 웹 서버)와 실행 분리` · `202 Accepted` · `SQS(비동기 큐) + Non-VPC Lambda`
- **멘트**: "첫 번째 핵심은 **웹 서버 EC2(가상 웹 서버)와 코드 실행 환경의 물리적 분리**입니다. 웹 서버는 인증과 조회처럼 안정적인 응답을 유지해야 하고, 채점 영역은 임의 코드를 실행하므로 독립 격리가 필수입니다. 그래서 **EC2는 요청을 받아 `202` 응답으로 빠르게 접수만** 하고, 실제 실행은 **비동기 메시지 큐 SQS(비동기 큐) 뒤의 VPC(가상 사설망) 밖 독립 Lambda(서버리스 컴퓨팅)**가 전담하도록 나누었습니다."

#### `p.4` 2. 실습실 계정(Learner Lab)의 제약을 AWS 조합으로 해결 (30초)
- **키워드**: `표준 IAM(권한 관리) LabRole 단일 재사용` · `API GW + WAFv2(웹 방화벽)` · `Lambda 4+4+2`
- **멘트**: "이 시스템은 **AWS Academy Learner Lab 정책을 준수하면서도 상용 수준의 보안과 확장성**을 갖추도록 설계했습니다. 표준 권한 `LabRole` 중심으로 리소스를 통합했고, 즉시 HTTPS 암호화 통신을 제공하는 **API Gateway(API 관문)와 WAFv2(웹 방화벽)** 조합을 채택했습니다. 또 Lambda 동시성 10슬롯을 **`4+4+2` 격벽으로 배분**하고, RDS(관계형 DB) 풀을 **EC2당 8개**로 산정해 안정성을 높였습니다."

#### `p.5` 3. 전체 AWS 아키텍처 한눈에 보기 (35초)
- **키워드**: `17개 서비스 · 2-스택 IaC(코드형 인프라)` · `API GW → WAF → ALB(트래픽 분산기) → EC2 → SQS → Lambda → DDB/RDS`
- **멘트**: "전체 AWS 아키텍처입니다. API Gateway와 WAF를 거친 정상 요청이 Public Subnet의 ALB(트래픽 분산기)를 통해 Private Subnet EC2 2대로 분산됩니다. 코드가 제출되면 EC2가 언어별 SQS로 보내고, **VPC 밖 Lambda**가 3중 샌드박스에서 채점해 **DynamoDB(NoSQL DB)에 결과를 먼저 씁니다**. 이후 EC2가 RDS·S3(객체 스토리지)와 동기화하고, 이벤트는 **EventBridge, SOAR(보안 자동 대응), CloudWatch(통합 관제), SNS(실시간 알림)**로 연계됩니다. 실제 배포 화면을 보시겠습니다."

#### `p.6` ▶ [영상 ①] 실증 시연 ① : CloudFormation · VPC 3계층 · Secrets Manager & 웹 앱 (35초)
> 재생 파일: [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) *(35.2s · 진입 시 자동 재생)*
- **보이스오버**:
  - *(0~12초 CloudFormation)* "실제 AWS 관리 콘솔입니다. 네트워크 스택과 플랫폼 스택이 **CloudFormation(코드형 인프라) 2-스택으로 자동 배포**된 상태를 보실 수 있습니다."
  - *(13~23초 VPC Resource Map)* "VPC(가상 사설망) 리소스 맵을 열면 두 가용영역(`1a`·`1b`)에 Public, Private App(애플리케이션), Isolated DB **3계층 6개 서브넷**이 구성되어 있고, 오른쪽에 무료 **S3와 DynamoDB Gateway Endpoint(전용 연결점)**까지 연결되어 있습니다."
  - *(24~35초 Secrets & 웹앱)* "DB 암호와 비밀 헤더는 **Secrets Manager(비밀 관리 서비스)**에 분리 보관했고, 웹 앱에 접속하면 상단 배지에 현재 내 요청을 처리한 **실제 EC2 인스턴스 ID와 가용영역**이 실시간으로 표시됩니다."

---

### STEP 02 · 경계 보안 & VPC 다중 서버 분산 (`03:10` ~ `06:18`)

#### `p.7` STEP 02 위치 확인 : 경계 보안 & VPC 다중 서버 (10초)
- **키워드**: `앞단 경계(API GW·WAF)` · `VPC 3계층` · `ALB + Multi-AZ(다중 가용영역) ASG(자동 확장)`
- **멘트**: "두 번째는 앞단 경계 영역으로, 유해 요청을 선별하고 정상 트래픽만 다중 가용영역 EC2로 균등 분산하는 구조입니다."

#### `p.8` 4. VPC 네트워크 격리 : Public · Private App · Isolated DB 3계층 (30초)
- **키워드**: `Public(ALB)` · `Private App(EC2 + NAT 아웃바운드 게이트웨이)` · `Isolated DB(RDS 3306)` · `Gateway Endpoint`
- **멘트**: "VPC 내부는 3계층으로 분리했습니다. 외부 인터넷과 닿는 자원은 Public Subnet의 ALB뿐이고, EC2는 사설 망에서 NAT(아웃바운드 게이트웨이)를 통해서만 외부 통신을 합니다. RDS MySQL은 **인터넷 경로가 없는 Isolated Subnet(격리 망)**에 두어 EC2 보안 그룹의 `3306` 포트만 허용했고, S3·DynamoDB는 무료 **Gateway Endpoint(전용 연결점)**로 직결해 속도와 비용 효율을 높였습니다."

#### `p.9` 5. 경계 보안 ① : API Gateway 우회 접속 시 ALB 403 차단 (25초)
- **키워드**: `단일 진입점 강제` · `API GW → X-Origin-Verify 주입` · `ALB 리스너 403 응답`
- **멘트**: "모든 트래픽이 정문 API Gateway를 거치도록 단일 진입점을 강제했습니다. API Gateway가 Secrets Manager(비밀 관리)의 `X-Origin-Verify` 헤더를 매 요청에 자동 첨부하면, ALB 리스너가 이를 검증해 일치하는 요청만 EC2로 전달하고 직접 접근은 즉시 `403`을 반환합니다."

#### `p.10` 5. 경계 보안 ② : AWS WAFv2 SQL Injection 공격 차단 (25초)
- **키워드**: `WAFv2(웹 방화벽)` · `SQLi(SQL 삽입 공격)·Common Rule·Rate Limit 1,500` · `/api/submit 역할 분리`
- **멘트**: "ALB 앞 **AWS WAFv2(웹 방화벽)**는 SQLi(SQL 삽입 공격), 공통 웹 취약점 규칙, 분당 1,500회 제한으로 악성 패턴을 입구에서 차단합니다. 한편 코드 제출 본문에는 구문상 따옴표나 SQL 키워드가 포함되므로 `/api/submit`은 WAF 검사를 면제하고 백엔드 **SQL 파라미터 바인딩**이 DB 안전을 전담하게 역할을 분리했습니다."

#### `p.11` 6. 트래픽 분산(ALB) : Multi-AZ EC2 2대 50 : 50 균등 처리 (20초)
- **키워드**: `Multi-AZ 1a·1b` · `Target Group(대상 그룹) 2/2 Healthy` · `50:50 균등 분산`
- **멘트**: "정상 요청은 서로 다른 가용영역(`us-east-1a`, `1b`)의 `Healthy`(정상) EC2 2대로 라운드로빈 분산됩니다. 사이트의 20회 분산 테스트를 실행하면 `1a` 10회, `1b` 10회로 정확히 `50:50` 균등 처리됩니다."

#### `p.12` 7. 탄력성(Auto Scaling) : 부하 시 EC2 2대 → 최대 6대 자동 증설 (25초)
- **키워드**: `ASG(자동 확장 그룹) Min 2 / Max 6` · `CPU 40% 또는 응답 1.5초 시 +2대` · `6 × 풀8 = 48 < DB 66`
- **멘트**: "CPU 40% 초과나 응답 1.5초 지연 시 ASG(자동 확장 그룹)가 2대씩 최대 6대까지 EC2를 자동 증설합니다. 소형 RDS의 최대 66연결을 지키도록 EC2당 DB 풀을 8개로 산정해, **최대 6대가 가동돼도 `48 < 66`으로 여유 연결 18개를 항상 보존**합니다."

#### `p.13` ▶ [영상 ②] 실증 시연 ② : WAF SQLi 403 · ALB 50:50 분산 · Target Group & ASG (43초)
> 재생 파일: [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) *(43.2s)*
- **보이스오버**:
  - *(0~14초 WAF 차단 & 콘솔)* "URL 파라미터에 SQL Injection(SQL 삽입 공격) 패턴을 넣으면 즉시 **`403 Forbidden`** 응답이 반환되고, AWS WAFv2(웹 방화벽) 콘솔의 **`Sampled requests`에 `BLOCK` 기록**이 정확히 집계됩니다." *(Space 1초 정지 후 `BLOCK` 강조)*
  - *(15~28초 ALB 50:50)* "이어서 사이트에서 `ALB 분산 테스트 20회`를 누르면 `us-east-1a` 10건, `1b` 10건으로 정확히 `50:50` 분산됩니다."
  - *(29~43초 TG & ASG)* "EC2 Target Group(대상 그룹) 콘솔의 `2/2 Healthy` 상태와 ASG(자동 확장 그룹)의 최소 2대~최대 6대 정책까지 실제 동작을 확인할 수 있습니다."

---

### STEP 03 · 비동기 큐 · 격리 Lambda · DynamoDB (`06:18` ~ `09:05`)

#### `p.14` STEP 03 위치 확인 : 비동기 큐 · 격리 Lambda · DynamoDB (10초)
- **키워드**: `언어별 SQS(비동기 큐)` · `Lambda 4+4+2 격벽` · `Non-VPC → DynamoDB 직접 기록`
- **멘트**: "세 번째 흐름은 코드 제출 직후 뒷단에서 채점을 처리하는 비동기 큐와 서버리스 채점 파이프라인입니다."

#### `p.15` 8. 비동기 큐(SQS) 분리 & Lambda 4+4+2 동시성 격리(Bulkhead) (35초)
- **키워드**: `Python·JS SQS 분리` · `최대 동시성 4+4` · `Bulkhead(격벽) 패턴 2슬롯 확보`
- **멘트**: "Python과 Node.js 채점 큐를 분리하고 각 SQS 트리거의 **최대 동시 실행을 `4`개씩**으로 배분했습니다. 전체 Lambda 10슬롯에 **`4+4+2` Bulkhead(격벽) 패턴**을 적용해, 채점이 집중돼도 다른 언어 큐와 실시간 `Run(코드 실행)`·보안 `SOAR Lambda`용 2슬롯이 항상 즉시 응답하도록 자원을 격리했습니다."

#### `p.16` 9. [실제 코드 ↔ 결과] EC2 → SQS 큐 전송 & Lambda → DynamoDB 직접 기록 (25초)
- **키워드**: `store.py send_message` · `Lambda → DynamoDB ConditionExpression(조건부 쓰기)` · `멱등성 보장`
- **멘트**: "왼쪽 `store.py`에서 EC2는 언어별 SQS 큐에 작업 JSON만 넣고 바로 응답합니다. 오른쪽 Non-VPC Lambda는 채점 후 **DynamoDB에 결과를 직접 기록**하며, `ConditionExpression`으로 `PENDING(대기)` 상태일 때만 갱신해 SQS 중복 전달에도 **멱등성(1회 반영)**을 보장합니다."

#### `p.17` 9. Python & Node.js 실시간 채점 실증 & 성공률 100% (15초)
- **키워드**: `Python 3.11 · Node.js 20` · `CW(CloudWatch) Error 0 · 성공률 100%`
- **멘트**: "Python 3.11과 Node.js 20 두 런타임 모두 Non-VPC Lambda 위에서 에러 `0`건, 성공률 `100%`로 안정적으로 동작합니다."

#### `p.18` 10. 실제 AWS 배포 중 발견해 고친 Node.js Lambda 버그 (15초 · *단축 시 10초*)
- **키워드**: `Lambda callback 인자 규격 검증` · `타입 가드 + DLQ(실패 격리 큐) Redrive`
- **멘트**: "AWS 배포 검증 중 Node.js Lambda 3번째 인자로 런타임 `callback` 함수가 전달되는 규격을 확인해 타입 가드를 적용했고, DLQ(실패 격리 큐) Redrive(재투입) 복구 동작까지 실증했습니다."

#### `p.19` ▶ [영상 ③] 실증 시연 ③ : SQS 3큐 · Lambda 동시성 4+4 · 다국어 채점 & DynamoDB (52초)
> 재생 파일: [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) *(51.5s)*
- **보이스오버**:
  - *(0~18초 SQS & Lambda 콘솔)* "SQS(비동기 큐) 콘솔에 `python`, `javascript`, `dlq` 3개 큐가 분리된 화면과, 두 Lambda 트리거에 각각 **`최대 동시성: 4`** 및 성공률 `100%`가 기록된 실제 콘솔입니다." *(Space 1초 정지 후 `최대 동시성: 4` 강조)*
  - *(19~36초 웹 다국어 채점)* "웹에서 Python과 JavaScript 정답 코드를 연달아 제출하면 큐를 거쳐 각각 `67ms`, `235ms` 만에 `ACCEPTED`(정답)로 채점됩니다."
  - *(37~52초 DynamoDB)* "방금 채점된 두 건이 **DynamoDB `Explore items`** 테이블에 `language`, `status=ACCEPTED`, 그리고 `rds_synced` 동기화 플래그까지 즉시 기록된 모습입니다."

---

### STEP 04 · 장애 복원 · 보안 자동화 · 관측 & 알림 (`09:05` ~ `13:00`)

#### `p.20` STEP 04 위치 확인 : 장애 복원 · 보안 자동화 · 관측/알림 (10초)
- **키워드**: `DLQ & RDS 연속 채점 복원` · `3중 샌드박스 · SOAR(보안 자동 대응)` · `CW → SNS → Gmail`
- **멘트**: "마지막 STEP 04는 장애 복원, 보안 자동화, 그리고 실시간 관측·알림 폐루프 구조입니다."

#### `p.21` 11. 장애 복원 ① : 실패 작업 격리(DLQ) & Redrive(재투입 복구) (25초)
- **키워드**: `maxReceiveCount=2` · `DLQ(실패 격리 큐)` · `Redrive(재투입) 100% 복구`
- **멘트**: "특정 작업이 2회 연속 예외를 만나면 정상 큐 처리를 방해하지 않도록 즉시 **DLQ(실패 격리 큐)**로 분리합니다. 조치 후 콘솔이나 관리자 화면에서 `Redrive`(재투입)를 실행하면 본 큐로 돌아가 정상 `ACCEPTED`로 복구됩니다."

#### `p.22` 12. 장애 복원 ② : RDS 장애 시 Degraded Mode(임시 우회) 무중단 채점 (40초)
- **키워드**: `Circuit Breaker(회로 차단기) 25s` · `TTLCache + DynamoDB 연속 채점` · `rds_synced 자동 동기화`
- **멘트**: "핵심 안정성 장치인 **RDS(관계형 DB) 무중단 연속 채점 모드**입니다. DB 점검이나 일시 단절이 감지되면 **Circuit Breaker(회로 차단기)**가 25초간 작동해 대기 지연을 막고, 즉시 **TTLCache(만료 캐시)와 DynamoDB 기반 Degraded Mode(연속 동작 모드)**로 전환됩니다. 덕분에 **DB 점검 중에도 문제 조회와 채점이 중단 없이 통과**하며, 복구 시 백그라운드 워커가 미반영(`rds_synced=false`) 이력을 자동 동기화합니다."

#### `p.23` 13. 3중 보안 샌드박스 & SOAR(보안 위반 자동 차단) (35초)
- **키워드**: `1차 AST(추상 구문 트리) · 2차 rlimit · 3차 격리` · `3회 누적 → EventBridge → SOAR(보안 자동 대응)` · `60초 403`
- **멘트**: "보안은 예방부터 자동 차단까지 폐루프로 연결했습니다. Lambda 내부에서 **1차 AST(추상 구문 트리) 구문 분석**, **2차 OS 리소스 제한**(CPU·메모리 256MB·파일 1MB), **3차 독립 서브프로세스**로 실행합니다. 여기에 `SECURITY_BLOCKED`(보안 차단)가 3회 누적되면 EventBridge가 **SOAR(보안 자동 대응) Lambda**를 실행해 4번째 요청부터 60초간 `403` 차단으로 계정을 보호합니다."

#### `p.24` 14. 운영 기능 : 공유 Rate Limit(429) & 출제 자동 검증 (15초 · *단축 시 10초*)
- **키워드**: `공유 Rate Limit(429, 요청 한도 초과)` · `Workflow Lambda 출제 자동 검증`
- **멘트**: "다중 EC2 환경에서도 **DynamoDB 공유 카운터**로 분당 20회 요청 한도(`429`)를 일관되게 적용하고, 신규 문제는 Workflow Lambda 검증을 통과해야만 `PUBLISHED`(공개)로 전환됩니다."

#### `p.25` 15. 관측성 ① : CloudWatch 통합 대시보드 & Logs Insights 실시간 분석 (15초)
- **키워드**: `CW(CloudWatch, 통합 관제)` · `Logs Insights 실시간 분석`
- **멘트**: "EC2 CPU부터 Lambda 호출·정답·시간초과·보안차단 지표까지 **CloudWatch(통합 관제) 단일 대시보드**에 모았고, `Logs Insights`로 언어별 판정 분포를 즉시 분석합니다."

#### `p.26` 15. 관측성 ② : 보안 위반 1건 발생 → CloudWatch 경보 → SNS Gmail 수신 (20초)
- **키워드**: `MetricFilter >= 1` · `OK → ALARM` · `SNS(실시간 알림) → Gmail 수신`
- **멘트**: "보안 차단 로그가 단 1건만 기록돼도 CloudWatch Alarm이 `ALARM` 상태로 전환되어, **SNS(실시간 알림 서비스)를 통해 관리자 Gmail로 즉시 경보 메일**이 발송됩니다."

#### `p.27` 16. IaC(코드형 인프라) · 비밀키 분리 · 운영 최적화 (20초)
- **키워드**: `CFN(CloudFormation) 2-스택 + S3 수명주기` · `테스트 34/34` · `백 데이터 · 권한 분리`
- **멘트**: "17개 서비스 전체를 CloudFormation(코드형 인프라) 2-스택과 S3 수명주기·단일 NAT로 최적화했고, 사전 백 데이터 적재, `is_admin` 권한 분리, 테스트 **34/34 통과**까지 검증을 마쳤습니다. 마지막 STEP 04 실증 영상을 보시겠습니다."

#### `p.28` ▶ [영상 ④] 실증 시연 ④ : 대회/표절 · RDS 25초 장애 복구 · SOAR · CloudWatch & Gmail (33초)
> 재생 파일: [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) *(32.7s)*
- **보이스오버**:
  - *(0~12초 백데이터 & RDS 연속 모드)* "사전 적재된 **실시간 ICPC(국제 대학생 프로그래밍 경시대회 방식) 스코어보드와 P1 표절 100% 탐지** 화면에 이어, **RDS(관계형 DB) 25초 연결 중단 시뮬레이션 중에도 채점이 통과하고 복구 즉시 자동 동기화**되는 모습입니다."
  - *(13~23초 보안 차단 & CW)* "`os.system` 위험 코드를 제출해 `SECURITY_BLOCKED`가 기록되면, **CloudWatch(통합 관제) 대시보드와 경보가 즉시 `ALARM` 상태로 전환**됩니다."
  - *(24~33초 Gmail)* "마지막으로 **실제 제 Gmail 수신함에 `ALARM: online-judge-security-blocked` 경보 메일이 즉시 도착해 열람되는 화면**까지 확인하실 수 있습니다." *(Space 1초 정지 강조)*

---

### 마무리 & Q&A (`12:43` ~ `13:00`+)

#### `p.29` Thank you! (15초)
- **멘트**: "정리하면 이 프로젝트는 코드 채점 기능 위에 **경계 보안·다중 분산·비동기 격리·무중단 장애 복원·자동 관제 알림**까지 전 과정을 CloudFormation(코드형 인프라)으로 완성한 AWS 클라우드 아키텍처입니다. 경청해 주셔서 감사합니다. 질문 받겠습니다."

---

## 3. 아키텍처 중심 심화 Q&A 16선 *(질의응답 집중 대비)*

> **발표장 활용 팁**: 질문이 나오면 하단 마우스 호버 툴바(`STEP 1~4 영상`) 또는 `#페이지번호`로 해당 구조 장표·콘솔 영상을 띄우면서 자신 있게 답변하세요.

---

### A. 네트워크 · 경계 보안

#### 1. Q. CloudFront(CDN) 대신 API Gateway(HTTP API)를 앞단 진입점으로 채택한 이유는 무엇인가요?
- **핵심 결론**: Learner Lab 환경의 표준 정책에 맞춰 **별도 도메인·인증서 발급 절차 없이도 관리형 HTTPS(암호화 통신), 스테이지 유량 제어(Throttling), 비밀 헤더(`X-Origin-Verify`) 자동 주입을 한 번에 구현**하기 위해 `API Gateway HTTP API`를 선택했습니다.
- **상세 기술 설명**:
  - `API Gateway HTTP API`는 생성 즉시 AWS 관리형 TLS(Transport Layer Security) 엔드포인트(`*.execute-api.us-east-1.amazonaws.com`)를 제공하며, 라우트 통합 설정에서 백엔드 ALB(애플리케이션 트래픽 분산기)로 전달되는 모든 요청에 비밀 헤더 `X-Origin-Verify`를 자동으로 첨부합니다.
  - 동시에 스테이지 수준의 `RateLimit`·`BurstLimit` 설정으로 1차 트래픽 유량을 제어합니다.
- **확장성 설명**: 정적 UI 캐싱 및 글로벌 엣지 가속이 필요한 상용 환경으로 확장할 때는 기존 API Gateway·ALB 앞단에 `CloudFront + ACM(인증서 관리) + Edge WAF`를 그대로 연결해 무중단으로 확장할 수 있습니다.
- **참고**: `p.4`, `p.9`, `STEP 2 영상(#13)`

#### 2. Q. API Gateway → ALB 구간의 보안 검증은 어떻게 이루어지나요?
- **핵심 결론**: AWS 리전 내부 백본 네트워크 경유와 **`Secrets Manager`(비밀 관리 서비스) 기반의 동적 비밀 헤더(`X-Origin-Verify`) 검증**을 결합해 정문을 거치지 않은 직접 접근을 `403`으로 완벽히 차단합니다.
- **상세 기술 설명**:
  - `API Gateway` → `ALB` 통신은 외부 공용 인터넷망이 아니라 AWS 내부 백본 네트워크를 통해 라우팅됩니다.
  - 비밀 헤더 값은 소스코드나 템플릿에 평문으로 두지 않고 `Secrets Manager`에서 안전하게 관리하며, ALB 리스너 규칙에서 해당 헤더가 정확히 일치할 때만 EC2 Target Group(대상 서버 그룹)으로 라우팅합니다.
- **확장성 설명**: 커스텀 도메인과 ACM(AWS Certificate Manager) 인증서를 적용하는 상용 구성에서는 ALB 443 리스너까지 추가해 End-to-End TLS 암호화로 바로 확장할 수 있습니다.
- **참고**: `p.4`, `p.9`

#### 3. Q. WAF에서 `/api/submit` 경로를 SQLi 규칙 예외로 두면, 해당 경로의 보안은 어떻게 보장하나요?
- **핵심 결론**: **입구 방어(WAFv2)**와 **데이터 계층 방어(Prepared Statement 파라미터 바인딩)**, 그리고 **실행 계층 방어(Lambda 3중 샌드박스)**로 보안 책임을 계층화해 정탐률과 안정성을 동시에 확보했습니다.
- **상세 기술 설명**:
  - 온라인 코드 채점 서비스 특성상 사용자가 제출하는 정상 소스코드 안에 `"SELECT"`, 따옴표(`'`), `"OR"` 같은 문자열이 포함되는 경우가 많습니다. 따라서 `/api/submit` 경로는 WAFv2(웹 방화벽)의 SQLi(SQL 삽입 공격) 시그니처 검사에서 제외해 정상적인 코드 제출을 보장하고, 동시에 WAF의 IP Rate Limit(`1,500/60s`)은 그대로 적용합니다.
  - 대신 백엔드 DB 계층은 **Pydantic(데이터 스키마 검증) + 100% SQL 파라미터 바인딩(Prepared Statement)**으로 소스코드를 순수 문자열 파라미터로만 안전하게 처리하며, 코드 내부의 악성 로직은 Lambda 3중 샌드박스가 전담해 검사합니다.
- **참고**: `p.10`, `p.23`, `STEP 2 영상(#13)`

---

### B. 서버리스 · 격리 샌드박스 · 큐

#### 4. Q. 채점 환경으로 ECS(컨테이너)나 EC2 Docker 대신 AWS Lambda(Python/Node.js)를 선택한 이유는 무엇인가요?
- **핵심 결론**: **Firecracker microVM(가상 머신) 수준의 커널 격리**, 유휴 시간 과금 제로(0원), 그리고 **`SQS MaximumConcurrency` 기반의 정교한 동시성 제어**를 가장 깔끔하게 달성할 수 있었기 때문입니다.
- **상세 기술 설명**:
  - 웹 서버 EC2 내부에 Docker를 띄우는 방식보다 AWS Lambda는 호출마다 독립적인 Firecracker microVM 위에서 실행되므로 호스트 웹 서버와의 커널·파일시스템 간섭이 전혀 발생하지 않습니다.
  - 또한 별도의 컨테이너 클러스터 상시 유지 비용이나 수십 초의 노드 스케일아웃 대기 없이 트래픽 변화에 즉각 응답합니다.
- **확장성 설명**: 추후 C/C++이나 Java처럼 별도 컴파일러 바이너리가 필요한 언어로 확장할 때는 Lambda `Container Image(ECR, 탄력적 컨테이너 저장소)` 또는 `ECS Fargate Spot` 워커를 추가해 동일한 SQS 파이프라인에 자연스럽게 연결할 수 있습니다.
- **참고**: `p.3`, `p.15`, `p.17`

#### 5. Q. 왜 채점 Lambda를 VPC(가상 사설망) 내부에 넣지 않고 VPC 밖(Non-VPC)에 두었나요?
- **핵심 결론**: **① 내부망 DB·EC2로의 네트워크 접근 자체를 물리적으로 차단**하고 **② VPC ENI(Elastic Network Interface) 초기화 지연을 없애 콜드스타트를 최소화**하기 위한 의도적 설계입니다.
- **상세 기술 설명**:
  - 채점용 Lambda는 Non-VPC 환경에서 실행되므로 Isolated Subnet(격리 망)에 있는 RDS MySQL이나 Private Subnet의 EC2 대역으로 나가는 네트워크 라우팅 경로 자체가 존재하지 않습니다.
  - 덕분에 코드 실행 영역의 보안 격리 수준을 최고 단계로 끌어올렸고, 판정 결과 저장과 테스트케이스 조회만 IAM(권한 관리) 역할을 통해 관리형 **DynamoDB와 S3** API로 안전하게 처리합니다.
- **참고**: `p.3`, `p.8`, `p.16`

#### 6. Q. Lambda 내부 3중 샌드박스(AST·rlimit·Subprocess)는 구체적으로 어떻게 동작하며 다층 방어를 이루나요?
- **핵심 결론**: **정적 구문 선별(AST) → 커널 자원 제한(`resource.setrlimit`) → 환경변수 격리 Subprocess → Firecracker VM + Non-VPC(네트워크·권한 방어)**의 4중 심층 방어(Defense-in-Depth) 구조입니다.
- **상세 기술 설명** (`judge/sandbox.py`, `judge_js/sandbox.js`):
  1. **Layer 1 (AST, 추상 구문 트리 검사)**: 실행 전 Python `ast.parse`로 구문을 분석해 `FORBIDDEN_BUILTINS`(`eval`, `exec`, `open`, `__import__` 등) 및 `FORBIDDEN_ATTRS`(`__subclasses__`, `__globals__` 등)가 발견되면 실행 자체를 생략하고 `SECURITY_BLOCKED`로 종결합니다.
  2. **Layer 2 (OS 커널 자원 제한)**: 자식 프로세스의 `preexec_fn`에서 `RLIMIT_CPU`(CPU 시간), `RLIMIT_FSIZE`(파일 1MB), `RLIMIT_AS`(메모리 256MB), `RLIMIT_NPROC`(프로세스 32개)을 걸어 과도한 자원 점유를 커널 수준에서 즉시 종료합니다.
  3. **Layer 3 (격리 Subprocess & Clean Env)**: `env=SAFE_ENV`로 AWS 자격증명 환경변수(`AWS_ACCESS_KEY_ID`, `AWS_SESSION_TOKEN` 등)를 완전히 제거한 임시 작업 디렉터리에서 실행하므로, 내부 AWS 자격증명 접근을 원천 봉쇄합니다.
  4. **폐루프 자동 대응(SOAR)**: 동일 계정의 보안 위반이 3회 누적되면 EventBridge가 `soar_handler.py`를 트리거해 DynamoDB 쿨다운으로 4번째 요청부터 입구에서 `403` 차단합니다.
- **참고**: `p.23`, `STEP 4 영상(#28)`

#### 7. Q. Lambda 동시성을 `4 + 4 + 2`로 배분한 근거와, SQS Standard 큐의 중복 전달 처리는 어떻게 하나요?
- **핵심 결론**: **Bulkhead(격벽) 패턴(`4+4+2`)으로 실시간 제어 슬롯을 상시 확보**하고, SQS 중복 전달은 **DynamoDB 조건부 쓰기(`ConditionExpression`)로 멱등성(Idempotency)**을 완벽히 보장합니다.
- **상세 기술 설명**:
  - Learner Lab 환경의 전체 Lambda 동시 실행 규모(10슬롯)에 맞춰 `MaximumConcurrency: 4`(Python SQS) + `MaximumConcurrency: 4`(JS SQS)를 설정함으로써, 특정 언어 채점 요청이 폭주하더라도 나머지 `2`슬롯에서 실시간 `Run`, `Workflow` 출제 검증, `SOAR` 보안 대응 Lambda가 지연 없이 실행됩니다.
  - SQS Standard 큐는 높은 처리량과 확장성을 제공하는 대신 최소 1회(*At-least-once*) 전달 모델을 따르므로, `backend/store.py`와 Lambda는 DynamoDB 상태 갱신 시 **`ConditionExpression="#st = :pending"`** 조건부 쓰기를 수행해 첫 번째 완료 결과만 확정하고 중복 메시지는 안전하게 무시합니다.
- **참고**: `p.15`, `p.16`, `STEP 3 영상(#19)`

#### 8. Q. SQS FIFO(선입선출) 큐 대신 Standard(표준) 큐를 사용한 이유는 무엇인가요?
- **핵심 결론**: 온라인 코드 채점은 서로 다른 사용자의 제출 간 엄격한 실행 순서가 요구되지 않으므로, **높은 TPS(초당 처리량)와 낮은 비용의 `Standard` 큐 + DynamoDB 조건부 멱등성** 조합이 가장 효율적입니다.
- **상세 기술 설명**:
  - 서로 다른 문제·언어 제출은 독립적으로 처리되어도 무방하며, 오히려 오래 걸리는 채점이 앞에 있더라도 뒤의 가벼운 채점이 먼저 완료되는 것이 사용자 체감 응답 속도 면에서 유리합니다.
  - 중복 전달 가능성은 7번 설명처럼 DynamoDB `ConditionExpression`과 RDS `ON DUPLICATE KEY UPDATE`로 100% 안전하게 제어했습니다.
- **참고**: `p.15`, `p.16`

---

### C. DB · 정합성 · 확장성 · 장애 격리

#### 9. Q. DynamoDB(NoSQL)와 RDS MySQL(관계형 DB) 두 저장소를 함께 쓰는 이유는 무엇인가요?
- **핵심 결론**: **초저지연 비동기 판정 기록·공유 상태 관리(DynamoDB)**와 **관계형 대회 순위·표절 분석 조회(RDS MySQL)**로 역할을 분담해, **성능·격리·무중단 연속 채점(Degraded Mode)** 세 마리 토끼를 모두 잡았습니다.
- **상세 기술 설명**:
  - **DynamoDB (`online-judge-submissions`)**: Non-VPC Lambda가 내부망 DB 접속 없이 빠르게 판정(`ACCEPTED`/`WA`/`TLE`)을 기록하고, 다중 EC2가 공유하는 Rate Limit(분당 20회)과 SOAR 쿨다운 상태를 24시간 TTL(Time To Live, 자동 만료)로 가볍게 유지합니다.
  - **RDS MySQL**: 사용자 계정, 문제 정보, **ICPC 실시간 대회 순위(오답 +20분 패널티 계산)**, **표절 탐지 쌍 조회**처럼 SQL 조인과 정렬이 필요한 핵심 영구 데이터를 관리합니다.
  - 채점 완료 후 EC2가 `rds_synced=false` 항목을 읽어 RDS에 최종 반영하므로 두 저장소가 항상 정합성을 유지합니다.
- **참고**: `p.16`, `p.22`, `p.24`, `STEP 3·4 영상(#19, #28)`

#### 10. Q. RDS 연속 채점 모드(Degraded Mode) 중에 EC2 인스턴스가 교체되어도 데이터 정합성이 유지되나요?
- **핵심 결론**: **100% 유지됩니다.** 판정 원본(Source of Truth)이 단일 EC2 메모리가 아니라 다중 AZ(가용영역) 관리형 저장소인 **DynamoDB와 S3**에 영구 보관되기 때문입니다.
- **상세 기술 설명**:
  - RDS 점검 또는 연결 단절 시 Circuit Breaker(회로 차단기, 25초 `OPEN`)가 동작하더라도, 채점 결과 자체는 SQS → Lambda를 통해 이미 **DynamoDB(`rds_synced=false`)와 S3 감사로그**에 영구 저장됩니다.
  - 따라서 그사이 특정 EC2가 교체·재시작되더라도, 다른 가용영역의 EC2나 ASG가 새로 띄운 EC2가 RDS 복구 직후 DynamoDB의 미반영(`rds_synced=false`) 항목들을 읽어 RDS에 자동으로 동기화합니다.
- **참고**: `p.22`, `STEP 4 영상(#28)`

#### 11. Q. RDS는 Single-AZ(단일 가용영역)로 구성하면서 왜 DB 서브넷 그룹은 2개 AZ에 배치했나요?
- **핵심 결론**: AWS RDS 서비스의 표준 규격(`DBSubnetGroup`은 최소 2개 이상의 AZ 필수)을 정확히 준수하는 동시에, 개발·시연 환경의 비용 효율을 위해 인스턴스 옵션만 `MultiAZ: false`로 설정했기 때문입니다.
- **상세 기술 설명**:
  - `infra/01-network.yaml`에서 `us-east-1a`와 `1b` 두 가용영역에 Isolated DB 서브넷을 미리 구성해 두었고, `02-platform.yaml`에서 이를 `DBSubnetGroup`으로 묶어 연결했습니다.
  - 덕분에 네트워크 구조 재설계 없이 CloudFormation 파라미터에서 `MultiAZ: true`만 켜면 즉시 Multi-AZ 고가용성 DB로 전환할 수 있는 유연성을 갖추었습니다.
- **참고**: `p.4`, `p.8`

#### 12. Q. Auto Scaling(자동 확장)으로 EC2가 최대 6대까지 늘어나면 소형 RDS(`db.t3.micro`, 최대 연결 66개)의 연결 수는 어떻게 보호하나요?
- **핵심 결론**: **EC2 인스턴스당 DB 커넥션 풀을 `8개`로 정밀하게 산정(`6 × 8 = 48 < 66`)**하고, 순간 폭주 부하는 **동시 요청 64건 Load Shedding(`503`)과 Circuit Breaker**로 DB 앞단에서 안정적으로 조절합니다.
- **상세 기술 설명**:
  - `AutoScalingGroup`의 최대 인스턴스 수를 6대로 설계해 확장성과 DB 안정성 사이의 최적 균형점을 맞추었습니다.
  - EC2가 최대치인 6대까지 확장되어도 애플리케이션 커넥션은 최대 `48`개까지만 점유하므로, 관리자 작업 및 백그라운드 동기화용 여유 연결 `18`개가 항상 확보되어 안정적인 DB 성능을 유지합니다.
- **참고**: `p.4`, `p.12`

#### 13. Q. 사용자가 코드를 제출한 직후 브라우저 창을 닫더라도 채점 결과는 DB에 정상 반영되나요?
- **핵심 결론**: **네, 정상 반영됩니다.** 프론트엔드 화면 폴링과 무관하게 백엔드 비동기 워커가 최종 동기화까지 책임지기 때문입니다.
- **상세 기술 설명**:
  - 브라우저 화면의 `/api/submissions/{id}` 폴링은 진행 상태를 실시간으로 보여주기 위한 용도이며, 실제 채점과 저장은 SQS → Lambda → DynamoDB 경로에서 독립적으로 완료됩니다.
  - 또한 EC2 내부 백그라운드 Reconcile(정합성 동기화) 스레드가 `rds_synced=false` 항목을 주기적으로 수거해 RDS에 반영하므로, 사용자가 창을 닫고 다시 로그인해도 동일한 결과를 확인할 수 있습니다.
- **참고**: `p.16`, `p.22`

---

### D. IaC · 운영 · 비용 · 실무 전환

#### 14. Q. CloudFormation(IaC) 템플릿을 `01-network.yaml`과 `02-platform.yaml` 2개 스택으로 나눈 이유는 무엇인가요?
- **핵심 결론**: **① 인프라 변경 주기 분리(Life-cycle Separation)**와 **② 애플리케이션 재배포 시 네트워크·S3 버킷 자산의 안전한 보존 및 빠른 배포 속도**를 확보하기 위해서입니다.
- **상세 기술 설명**:
  - **스택 1 (`01-network.yaml`)**: 변경이 거의 없는 기반 망(VPC, 6개 서브넷, NAT, Gateway Endpoint, 보안 그룹, 버전 관리 Assets S3 버킷)을 배포하고 핵심 ID를 `Export`합니다.
  - **스택 2 (`02-platform.yaml`)**: `!ImportValue`로 네트워크를 참조하면서 비즈니스 로직과 자주 함께 바뀌는 컴퓨팅·메시징 계층(API GW, WAF, ALB, EC2 ASG, SQS, Lambda, RDS, CloudWatch)을 배포합니다.
  - 이 2-스택 구조 덕분에 플랫폼 계층만 업데이트·교체해도 기반 VPC IP 대역과 S3 자산 버킷이 안전하게 유지됩니다.
- **참고**: `p.5`, `p.27`, `STEP 1 영상(#6)`

#### 15. Q. 클라우드 운영 비용을 절감하기 위해 적용한 핵심 아키텍처 최적화 포인트는 무엇인가요?
- **핵심 결론**: **① 무료 VPC Gateway Endpoint(S3·DDB) ② S3 수명주기 30일/1일 자동 만료 ③ DynamoDB On-Demand + 24h TTL ④ 단일 NAT(`ENV=dev`) & `teardown.sh` 원클릭 정리** 4가지 비용 최적화를 구현했습니다.
- **상세 기술 설명**:
  - Private Subnet의 EC2가 S3나 DynamoDB와 통신할 때 NAT Gateway를 거치지 않고 AWS **무료 VPC Gateway Endpoint**로 직결되도록 라우팅을 구성해 데이터 전송 비용을 절감했습니다.
  - S3 버킷에는 수명주기 정책을 설정해 임시 채점 파일은 **1일 후**, 감사 로그는 **30일 후 자동 만료**되도록 구성했으며, DynamoDB 역시 요청량 기반 On-Demand 과금과 24시간 TTL 자동 삭제를 적용했습니다.
  - 개발·시연 프로파일(`ENV=dev`)에서는 단일 NAT로 비용을 통제하고, 종료 시 `scripts/teardown.sh`로 전체 스택을 깔끔하게 정리합니다.
- **참고**: `p.8`, `p.27`

#### 16. Q. 이 시스템을 상용 대규모 서비스 환경으로 고도화한다면 어떤 발전 방향을 제안하시겠나요?
- **핵심 결론**: 현재 탄탄히 구축된 4계층 구조를 기반으로 **① CloudFront(글로벌 CDN) + 전 구간 ACM HTTPS ② RDS Multi-AZ + RDS Proxy ③ ECR 컨테이너 기반 컴파일 언어 확장 ④ 서비스별 최소 권한 IAM & KMS CMK(고객 관리형 키)**로 자연스럽게 스케일업할 수 있습니다.
- **상세 기술 설명**:
  1. **글로벌 엣지 & 전 구간 TLS**: 앞단에 `CloudFront + ACM + Edge WAF`를 배치해 정적 UI 글로벌 캐싱과 End-to-End 443 HTTPS 구간 암호화를 적용합니다.
  2. **대규모 DB 풀링**: RDS를 `Multi-AZ`로 전환해 자동 장애 조치를 활성화하고, 앞단에 `RDS Proxy`를 두어 수백 대 규모의 EC2 오토스케일링 연결도 안정적으로 풀링합니다.
  3. **컴파일 언어 확장**: Lambda `Container Image(ECR)` 또는 `ECS Fargate Spot`으로 C/C++·Java·Go 등 컴파일 언어를 동일한 SQS/DynamoDB 파이프라인에 그대로 추가합니다.
  4. **세분화 보안**: 표준 단일 Role에서 서비스별 최소 권한 IAM Role(`EC2 Role`, `Judge Role`, `SOAR Role`)을 세분화하고, `KMS CMK`(고객 관리형 암호화 키)를 적용해 규제 준수 수준을 한 단계 높입니다.
- **참고**: `p.4`, `p.27`

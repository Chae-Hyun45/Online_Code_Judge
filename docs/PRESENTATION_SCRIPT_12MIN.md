# Online Code Judge 13분 실전 발표 대본 & 심화 Q&A 16선 (`Online_Code_Judge_발표용.html` 기준)

> **기준 파일**: [Online_Code_Judge_발표용.html](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표용.html) (**총 `29`장** = 본 슬라이드 25장 + STEP 1~4 실증 영상 4장, `docs/videos/` 동반)  
> **목표 시간**: **약 13분** (슬라이드 구조 설명 `약 10~11분` + AWS 콘솔·Gmail 영상 4편 `2분 43초`) + **질의응답 `3분+`** *(총 15~16분)*  
> **교수님 핵심 기준 반영**: **프로젝트 구조(격리·보안·분산·복원·관측)** 중심 · 백 데이터 사전 적재[seed_demo_data.py](file:///Users/hun/Online_Code_Judge/scripts/seed_demo_data.py) · **실제 AWS Management Console(관리 콘솔) + Gmail** 화면 실증 · 단위 테스트 `34/34` 통과 · 멀티 데모 계정(`is_admin` 관리자 권한 분리)  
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
| **AWS / EC2** | Amazon Web Services / Elastic Compute Cloud (가상 웹 서버) | **IAM** | Identity and Access Management (접근 권한 관리) |
| **VPC / NAT** | Virtual Private Cloud (가상 사설망) / Network Address Translation | **ASG / TG** | Auto Scaling Group (자동 확장) / Target Group (대상 그룹) |
| **WAF / SQLi** | Web Application Firewall (웹 방화벽) / SQL Injection | **ALB / AZ** | Application Load Balancer (트래픽 분산기) / Availability Zone (가용영역) |
| **SQS / DLQ** | Simple Queue Service (비동기 큐) / Dead-Letter Queue (실패 격리 큐) | **RDS / DDB** | Relational Database Service (관계형 DB) / DynamoDB (NoSQL DB) |
| **SOAR** | Security Orchestration, Automation & Response (보안 자동 대응) | **AST** | Abstract Syntax Tree (추상 구문 트리) |
| **CW / SNS** | CloudWatch (통합 관제) / Simple Notification Service (실시간 알림) | **IaC / CFN** | Infrastructure as Code (코드형 인프라) / CloudFormation |
| **TTL / ENI** | Time To Live (자동 만료 시간) / Elastic Network Interface | **ACM / KMS** | AWS Certificate Manager (인증서) / Key Management Service (키 관리) |
| **ECS / ECR** | Elastic Container Service / Elastic Container Registry | **CDN / TPS** | Content Delivery Network / Transactions Per Second (초당 처리량) |
| **HTTPS / TLS** | Hypertext Transfer Protocol Secure / Transport Layer Security | **FIFO / ICPC** | First-In First-Out (선입선출) / 국제 대학생 프로그래밍 경시대회 |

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
| **STEP 03** | `p.14` ~ `p.18` | SQS 큐 분리 + Lambda `4+4+2` 격벽 · DDB 기록 · 멀티 언어 100% · 런타임 정밀 검증 | 1분 55초 | `08:13` |
| **▶ 영상 ③** | **`p.19`** | [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) (**SQS 3큐 · Lambda 동시성 4+4 · 채점 · DDB 기록**) | **0분 52초** *(51.5s)* | **`09:05`** |
| **STEP 04** | `p.20` ~ `p.27` | DLQ Redrive · RDS 연속 채점 모드 · 3중 샌드박스/SOAR · 운영 · CW/SNS Gmail · IaC | 3분 05초 | `12:10` |
| **▶ 영상 ④** | **`p.28`** | [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) (**대회/표절 · RDS 연속 모드 복구 · SOAR · CW · Gmail**) | **0분 33초** *(32.7s)* | **`12:43`** |
| **마무리** | `p.29` | 아키텍처 핵심 요약 + Q&A 시작 | 0분 17초 | **`13:00`** |
| **질의응답** | (전체/툴바) | 교수님 Q&A (**아래 심화 16선** + 해당 슬라이드/영상 점프) | **3분+** | **`16:00+`** |

> **시간 조절 가이드 (10~15분 맞춤)**:
> - **여유 있을 때 (`13~14분`)**: 대본 그대로 또박또박 설명하고, 영상 4편 핵심 콘솔 수치(`BLOCK`, `2/2 Healthy`, `최대 동시성: 4`, `ALARM`)마다 `Space`로 1~2초 멈춰서 짚어줍니다.
> - **빠르게 11분 내 끝낼 때 (`p.14` 진입 시 `06:20` 초과)**: `p.18`(런타임 검증)과 `p.24`(운영 기능)를 각 한 문장(10초)으로 요약하고, **STEP 04(DLQ·RDS 연속 채점·SOAR·SNS)와 영상 ④** 비중을 유지합니다.
> - **요약 모드 (`1분 내 마무리 필요 시`)**: 어느 페이지에서든 **`G`** 키로 `33초` 통합 요약 영상[00_full_demo.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/00_full_demo.mp4)으로 핵심 콘솔을 한 번에 보여줍니다.

---

## 2. 슬라이드별 실전 큐카드 & 대본 (`p.1` ~ `p.29`)

### 도입 (`00:00` ~ `00:45`)

#### `p.1` 표지 (15초)
- **키워드**: `코드 실행 계층 격리` · `AWS(아마존 웹 서비스) 17개 서비스 4계층`
- **멘트**: "안녕하세요, `AWS 격리 샌드박스 기반 온라인 코드 채점 시스템`을 발표할 김채현입니다. 오늘은 **제출 코드를 네트워크·서버·실행 계층에서 어떻게 격리하고, DB 점검이나 보안 이벤트 중에도 중단 없이 동작하게 설계했는지** AWS 구조와 콘솔 영상 중심으로 설명드리겠습니다."
- **용어**:
  - `AWS` : Amazon Web Services, 아마존 웹 서비스
  - `DB` : Database, 데이터베이스

#### `p.2` 목차 : 오늘 살펴볼 4가지 흐름 (20초)
- **키워드**: `① 실행 분리 & 설계` → `② 경계 보안 & 다중 분산` → `③ 비동기 큐 & 격리 채점` → `④ 장애 복원 & 보안·알림`
- **멘트**: "발표는 코드 제출 시 AWS 내부에서 흐르는 4단계 순서로 진행합니다. 실행 분리 배경, 경계 보안과 다중 분산, 비동기 큐 기반 채점, 마지막으로 장애 복원과 보안·알림 폐루프까지 보고, 각 단계 끝마다 **실제 AWS 관리 콘솔 영상 4편**으로 동작을 확인하겠습니다."
- **용어**:
  - `AWS` : Amazon Web Services, 아마존 웹 서비스

---

### STEP 01 · 설계 배경 & 전체 아키텍처 (`00:45` ~ `03:10`)

#### `p.3` 1. 왜 '실행 환경'을 웹 서버(EC2)에서 분리했나? (35초)
- **키워드**: `EC2와 실행 분리` · `202 Accepted` · `SQS + Non-VPC Lambda`
- **멘트**: "첫 번째 핵심은 **웹 서버 EC2와 코드 실행 환경의 물리적 분리**입니다. 웹 서버는 인증과 조회처럼 안정적인 응답을 유지해야 하고, 채점 영역은 임의 코드를 실행하므로 독립 격리가 필수입니다. 그래서 **EC2는 요청을 받아 `202` 응답으로 빠르게 접수만** 하고, 실제 실행은 **비동기 메시지 큐 SQS 뒤의 VPC 밖 독립 Lambda(서버리스 컴퓨팅)**가 전담하도록 나누었습니다."
- **용어**:
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버
  - `SQS` : Simple Queue Service, 비동기 메시지 큐
  - `Non-VPC` : Non-Virtual Private Cloud, 가상 사설망 외부
  - `VPC` : Virtual Private Cloud, 가상 사설망

#### `p.4` 2. 실습실 계정(Learner Lab)의 제약을 AWS 조합으로 해결 (30초)
- **키워드**: `표준 IAM LabRole 단일 재사용` · `API GW + WAFv2` · `Lambda 4+4+2`
- **멘트**: "이 시스템은 **AWS Academy Learner Lab 정책을 준수하면서도 상용 수준의 보안과 확장성**을 갖추도록 설계했습니다. 표준 권한 `LabRole` 중심으로 리소스를 통합했고, 즉시 HTTPS 암호화 통신을 제공하는 **API Gateway와 WAFv2** 조합을 채택했습니다. 또 Lambda 동시성 10슬롯을 **`4+4+2` 격벽으로 배분**하고, RDS 풀을 **EC2당 8개**로 산정해 안정성을 높였습니다."
- **용어**:
  - `AWS` : Amazon Web Services, 아마존 웹 서비스
  - `IAM` : Identity and Access Management, 접근 권한 관리
  - `API GW` : Application Programming Interface Gateway, API 관문
  - `WAFv2` : Web Application Firewall v2, 웹 방화벽
  - `RDS` : Relational Database Service, 관계형 데이터베이스
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버

#### `p.5` 3. 전체 AWS 아키텍처 한눈에 보기 (35초)
- **키워드**: `17개 서비스 · 2-스택 IaC` · `API GW → WAF → ALB → EC2 → SQS → Lambda → DDB/RDS`
- **멘트**: "전체 AWS 아키텍처입니다. API Gateway와 WAF를 거친 정상 요청이 Public Subnet의 ALB를 통해 Private Subnet EC2 2대로 분산됩니다. 코드가 제출되면 EC2가 언어별 SQS로 보내고, **VPC 밖 Lambda**가 3중 샌드박스에서 채점해 **DynamoDB에 결과를 먼저 씁니다**. 이후 EC2가 RDS·S3와 동기화하고, 이벤트는 **EventBridge, SOAR, CloudWatch, SNS**로 연계됩니다. 실제 배포 화면을 보시겠습니다."
- **용어**:
  - `AWS` : Amazon Web Services, 아마존 웹 서비스
  - `IaC` : Infrastructure as Code, 코드형 인프라
  - `API Gateway` : Application Programming Interface Gateway, API 관문
  - `WAF` : Web Application Firewall, 웹 방화벽
  - `ALB` : Application Load Balancer, 트래픽 분산기
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버
  - `SQS` : Simple Queue Service, 비동기 메시지 큐
  - `VPC` : Virtual Private Cloud, 가상 사설망
  - `DB` : Database, 데이터베이스
  - `RDS` : Relational Database Service, 관계형 데이터베이스
  - `S3` : Simple Storage Service, 객체 스토리지
  - `SOAR` : Security Orchestration, Automation and Response, 보안 자동 대응
  - `SNS` : Simple Notification Service, 실시간 알림 서비스

#### `p.6` ▶ [영상 ①] 실증 시연 ① : CloudFormation · VPC 3계층 · Secrets Manager & 웹 앱 (25초)
> 재생 파일: [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) *(24.0s · 진입 시 자동 재생)*
- **보이스오버**:
  - *(0~6초 CloudFormation)* "실제 AWS 관리 콘솔입니다. 네트워크와 플랫폼 전체 17개 서비스·65개 리소스가 **CloudFormation(코드형 인프라)으로 일괄 자동 배포**된 상태입니다."
  - *(6~13초 VPC 리소스 맵)* "VPC 리소스 맵을 보면 두 가용영역(`1a`·`1b`)에 Public·App·DB **6개 서브넷**이 분리돼 있고, 오른쪽에 **NAT와 S3·DynamoDB VPC Endpoint**가 연결된 구조를 한눈에 확인할 수 있습니다."
  - *(13~18초 Secrets Manager)* "DB 비밀번호와 JWT 시크릿, 오리진 검증 토큰은 **Secrets Manager(비밀 관리 서비스)**에 코드 밖으로 분리 보관했습니다."
  - *(18~24초 실배포 웹 앱)* "실제 배포된 Code Judge 사이트에도 사전 백 데이터(`23건`·`8문제`)가 적재된 상태로 바로 실행됩니다."
- **용어**:
  - `VPC` : Virtual Private Cloud, 가상 사설망
  - `AWS` : Amazon Web Services, 아마존 웹 서비스
  - `DB` : Database, 데이터베이스
  - `S3` : Simple Storage Service, 객체 스토리지
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버

---

### STEP 02 · 경계 보안 & VPC 다중 서버 분산 (`03:10` ~ `06:18`)

#### `p.7` STEP 02 위치 확인 : 경계 보안 & VPC 다중 서버 (20초)
- **키워드**: `앞단 경계(API GW·WAF)` · `VPC 3계층` · `ALB + Multi-AZ ASG`
- **멘트**: "두 번째 흐름은 전체 아키텍처 중 빨간 박스로 표시된 **앞단 경계와 네트워크 계층**입니다. 이 구간에서는 크게 네 가지를 확인합니다. 외부와 내부를 나누는 **VPC 3계층 격리**, 정문 API Gateway와 WAF를 통한 **403 경계 차단**, Multi-AZ 기반 **ALB 50:50 트래픽 분산**, 그리고 부하 시 EC2를 최대 6대까지 늘리는 **ASG 자동 확장** 구조를 순서대로 살펴보겠습니다."
- **용어**:
  - `VPC` : Virtual Private Cloud, 가상 사설망
  - `API GW` : Application Programming Interface Gateway, API 관문
  - `WAF` : Web Application Firewall, 웹 방화벽
  - `ALB` : Application Load Balancer, 트래픽 분산기
  - `Multi-AZ` : Multi-Availability Zone, 다중 가용영역
  - `ASG` : Auto Scaling Group, 자동 확장 그룹
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버

#### `p.8` 4. VPC 네트워크 격리 : Public · Private App · Isolated DB 3계층 (30초)
- **키워드**: `Public(ALB)` · `Private App(EC2 + NAT 아웃바운드 게이트웨이)` · `Isolated DB(RDS 3306)` · `Gateway Endpoint`
- **멘트**: "VPC 내부는 3계층으로 분리했습니다. 외부 인터넷과 닿는 자원은 Public Subnet의 ALB뿐이고, EC2는 사설 망에서 NAT를 통해서만 외부 통신을 합니다. RDS MySQL은 **인터넷 경로가 없는 Isolated Subnet(격리 망)**에 두어 EC2 보안 그룹의 `3306` 포트만 허용했고, S3·DynamoDB는 무료 **Gateway Endpoint(전용 연결점)**로 직결해 속도와 비용 효율을 높였습니다."
- **용어**:
  - `VPC` : Virtual Private Cloud, 가상 사설망
  - `DB` : Database, 데이터베이스
  - `ALB` : Application Load Balancer, 트래픽 분산기
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버
  - `NAT` : Network Address Translation, 아웃바운드 게이트웨이
  - `RDS` : Relational Database Service, 관계형 데이터베이스
  - `S3` : Simple Storage Service, 객체 스토리지

#### `p.9` 5. 경계 보안 ① : API Gateway 우회 접속 시 ALB 403 차단 (25초)
- **키워드**: `단일 진입점 강제` · `API GW → X-Origin-Verify 주입` · `ALB 리스너 403 응답`
- **멘트**: "모든 트래픽이 정문 API Gateway를 거치도록 단일 진입점을 강제했습니다. API Gateway가 Secrets Manager(비밀 관리)의 `X-Origin-Verify` 헤더를 매 요청에 자동 첨부하면, ALB 리스너가 이를 검증해 일치하는 요청만 EC2로 전달하고 직접 접근은 즉시 `403`을 반환합니다."
- **용어**:
  - `API Gateway` : Application Programming Interface Gateway, API 관문
  - `ALB` : Application Load Balancer, 트래픽 분산기
  - `API GW` : Application Programming Interface Gateway, API 관문
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버

#### `p.10` 5. 경계 보안 ② : AWS WAFv2 SQL Injection 공격 차단 (25초)
- **키워드**: `WAFv2` · `SQLi·Common Rule·Rate Limit 1,500` · `/api/submit 역할 분리`
- **멘트**: "ALB 앞 **AWS WAFv2**는 SQLi, 공통 웹 취약점 규칙, 분당 1,500회 제한으로 악성 패턴을 입구에서 차단합니다. 한편 코드 제출 본문에는 구문상 따옴표나 SQL 키워드가 포함되므로 `/api/submit`은 WAF 검사를 면제하고 백엔드 **SQL 파라미터 바인딩**이 DB 안전을 전담하게 역할을 분리했습니다."
- **용어**:
  - `AWS` : Amazon Web Services, 아마존 웹 서비스
  - `WAFv2` : Web Application Firewall v2, 웹 방화벽
  - `SQL` : Structured Query Language, 데이터베이스 질의어
  - `SQLi` : SQL Injection, SQL 삽입 공격
  - `ALB` : Application Load Balancer, 트래픽 분산기
  - `WAF` : Web Application Firewall, 웹 방화벽
  - `DB` : Database, 데이터베이스

#### `p.11` 6. 트래픽 분산(ALB) : Multi-AZ EC2 2대 50 : 50 균등 처리 (20초)
- **키워드**: `Multi-AZ 1a·1b` · `Target Group 2/2 Healthy` · `고르게 분산`
- **멘트**: "정상 요청은 서로 다른 가용영역(`us-east-1a`, `1b`)의 `Healthy`(정상) EC2 2대로 고르게 분산됩니다. 사이트의 20회 분산 테스트를 실행했을 때도 `1a` 10회, `1b` 10회로 고르게 분산 처리되는 것을 확인할 수 있습니다."
- **용어**:
  - `ALB` : Application Load Balancer, 트래픽 분산기
  - `Multi-AZ` : Multi-Availability Zone, 다중 가용영역
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버

#### `p.12` 7. 탄력성(Auto Scaling) : 부하 시 EC2 2대 → 최대 6대 자동 증설 (25초)
- **키워드**: `ASG Min 2 / Max 6` · `CPU 40% 또는 응답 1.5초 시 +2대` · `6 × 풀8 = 48 < DB 66`
- **멘트**: "CPU 40% 초과나 응답 1.5초 지연 시 ASG가 2대씩 최대 6대까지 EC2를 자동 증설합니다. 소형 RDS의 최대 66연결을 지키도록 EC2당 DB 풀을 8개로 산정해, **최대 6대가 가동돼도 `48 < 66`으로 여유 연결 18개를 항상 보존**합니다."
- **용어**:
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버
  - `DB` : Database, 데이터베이스
  - `CPU` : Central Processing Unit, 중앙처리장치
  - `ASG` : Auto Scaling Group, 자동 확장 그룹
  - `RDS` : Relational Database Service, 관계형 데이터베이스

#### `p.13` ▶ [영상 ②] 실증 시연 ② : WAF SQLi 403 · ALB 분산 · Target Group & ASG (30초)
> 재생 파일: [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) *(28.6s)*
- **보이스오버**:
  - *(0~11초 WAF Web ACL & Sampled Requests)* "AWS WAFv2 관리형 규칙(`SQLiRuleSet`, `CommonRuleSet`)이 적용돼 있고, URL에 SQL Injection(`?id=0' OR '1'='1`) 공격을 보내면 **Sampled Requests에 즉시 `BLOCK` 차단**이 기록됩니다."
  - *(11~17초 ALB 분산 실증)* "사이트에서 `ALB 분산 테스트 20회`를 실행하면 `us-east-1a`(10회)와 `1b`(10회)로 요청이 고르게 분산되는 것을 확인할 수 있습니다."
  - *(17~29초 Target Group & ASG)* "EC2 Target Group 콘솔의 **`2/2 Healthy` 정상 상태**와 ASG의 `Min 2 → Max 6`(응답지연·CPU 이중 확장 정책)까지 실제 콘솔로 검증됩니다."
- **용어**:
  - `WAF` : Web Application Firewall, 웹 방화벽
  - `SQLi` : SQL Injection, SQL 삽입 공격
  - `ALB` : Application Load Balancer, 트래픽 분산기
  - `ASG` : Auto Scaling Group, 자동 확장 그룹
  - `URL` : Uniform Resource Locator, 웹 주소
  - `SQL` : Structured Query Language, 데이터베이스 질의어
  - `AWS` : Amazon Web Services, 아마존 웹 서비스
  - `WAFv2` : Web Application Firewall v2, 웹 방화벽
  - `TG` : Target Group, 대상 서버 그룹
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버

---

### STEP 03 · 비동기 큐 · 격리 Lambda · DynamoDB (`06:18` ~ `09:05`)

#### `p.14` STEP 03 위치 확인 : 비동기 큐 · 격리 Lambda · DynamoDB (20초)
- **키워드**: `언어별 SQS` · `Lambda 4+4+2 격벽` · `Non-VPC → DynamoDB 직접 기록`
- **멘트**: "세 번째 흐름은 코드 제출 직후 뒷단에서 채점을 처리하는 **비동기 큐와 서버리스 채점 파이프라인**입니다. 웹 서버가 채점 완료까지 기다리지 않고 언어별 SQS 큐에 작업만 넘기면, `4+4+2` 격벽으로 격리된 Lambda가 채점을 수행하고 Non-VPC 환경에서 DynamoDB에 결과를 직접 기록합니다. 다음 장부터 큐 분리와 실제 연동 코드, 그리고 멀티 언어 채점 결과를 차례로 보겠습니다."
- **용어**:
  - `SQS` : Simple Queue Service, 비동기 메시지 큐
  - `Non-VPC` : Non-Virtual Private Cloud, 가상 사설망 외부

#### `p.15` 8. 비동기 큐(SQS) 분리 & Lambda 4+4+2 동시성 격리(Bulkhead) (40초)
- **키워드**: `Lambda 전체 한도 10` · `Python 4 + JS 4 + 예비 2` · `Bulkhead(격벽) 격리`
- **멘트**: "현재 계정의 Lambda 전체 동시 실행 한도는 최대 `10`개입니다. 이를 **`4 + 4 + 2`로 실행 한도를 나눠 자원을 분리**했습니다. Python 채점 큐에 최대 `4`개, Node.js 채점 큐에 최대 `4`개만 배정해 한쪽 언어 채점이 폭주해도 서로의 자원을 뺏지 못하게 했고, 나머지 `2`개는 채점 큐에 할당하지 않고 비워둬서 사용자가 바로 눌러보는 **실시간 `Run(코드 실행)`과 보안 `SOAR(자동 차단)`**이 언제든 즉시 응답하도록 보장했습니다."
- **용어**:
  - `SQS` : Simple Queue Service, 비동기 메시지 큐
  - `SOAR` : Security Orchestration, Automation and Response, 보안 자동 대응

#### `p.16` 9. [실제 코드 ↔ 결과] EC2 → SQS 큐 전송 & Lambda → DynamoDB 직접 기록 (35초)
- **키워드**: `store.py send_message` · `Lambda → DynamoDB ConditionExpression(조건부 쓰기)` · `멱등성 보장`
- **멘트**: "실제 연동 코드입니다. 왼쪽 `store.py`에서 EC2는 채점이 끝날 때까지 기다리지 않고, `send_message`로 언어별 SQS 큐에 작업 JSON만 넣은 뒤 바로 `PENDING(대기)` 응답을 돌려줍니다. 덕분에 웹 서버가 채점 부하에 묶이지 않습니다. 오른쪽 Non-VPC Lambda는 채점을 마치면 EC2를 다시 거치지 않고 **DynamoDB `update_item`으로 결과를 직접 기록**합니다. 이때 `ConditionExpression`으로 상태가 `PENDING`일 때만 갱신하도록 조건을 걸어, SQS 특성상 같은 메시지가 중복 전달되더라도 **결과가 덮어써지지 않고 정확히 1회만 반영되는 멱등성을 보장**합니다."
- **용어**:
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버
  - `SQS` : Simple Queue Service, 비동기 메시지 큐
  - `JSON` : JavaScript Object Notation, 데이터 교환 형식
  - `Non-VPC` : Non-Virtual Private Cloud, 가상 사설망 외부

#### `p.17` 9. Python & Node.js 실시간 채점 실증 & 성공률 100% (25초)
- **키워드**: `Python 3.11 · Node.js 20` · `CW(CloudWatch) Error 0 · 성공률 100%`
- **멘트**: "실제 운영 환경에서 **Python 3.11과 Node.js 20** 두 런타임을 나란히 검증한 결과입니다. 언어별로 전용 Non-VPC Lambda를 분리해 두었기 때문에, 서로 다른 런타임 환경이나 라이브러리 충돌 없이 각자 독립적으로 채점을 수행합니다. CloudWatch 지표에서도 두 런타임 모두 **에러 `0`건, 성공률 `100%`**를 기록하며 안정적으로 동작하는 것을 확인했습니다."
- **용어**:
  - `CW` : CloudWatch, 통합 관제
  - `Non-VPC` : Non-Virtual Private Cloud, 가상 사설망 외부

#### `p.18` 10. 실제 AWS 배포 중 발견해 고친 Node.js Lambda 버그 (25초 · *단축 시 15초*)
- **키워드**: `Lambda callback 인자 충돌` · `안전장치(타입 가드) + DLQ 재처리`
- **멘트**: "실제 AWS에 배포해 검증하던 중 Node.js 채점 Lambda에서 오류가 하나 발생했습니다. AWS Lambda가 함수를 부를 때 3번째 인자로 `callback` 함수를 자동으로 넘겨주는데, 기존 코드가 이를 다른 값으로 받아들이면서 충돌이 난 것이었습니다. 3번째 인자가 함수인지 먼저 확인하는 **안전장치(타입 가드)**를 추가해 해결했고, 이때 실패해서 격리 큐(`DLQ`)에 빠져 있던 작업들도 **다시 정상 큐로 재투입(Redrive)해 유실 없이 모두 복구**되는 것까지 확인했습니다."
- **용어**:
  - `AWS` : Amazon Web Services, 아마존 웹 서비스
  - `DLQ` : Dead-Letter Queue, 실패 격리 큐

#### `p.19` ▶ [영상 ③] 실증 시연 ③ : Lambda 함수 분리 · 멀티 언어 채점 & DynamoDB (30초)
> 재생 파일: [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) *(28.3s)*
- **보이스오버**:
  - *(0~4초 Lambda 콘솔)* "AWS Lambda 콘솔에서 `online-judge-judge`(Python 3.11)와 `online-judge-judge-js`(Node.js 20.x)가 각각 독립 함수로 배포된 화면입니다."
  - *(4~18초 웹 멀티 언어 채점)* "웹에서 Python과 JavaScript 정답 코드를 연달아 제출하면 큐를 거쳐 각각 `67ms`, `235ms` 만에 `ACCEPTED`(정답)로 채점됩니다."
  - *(18~28초 DynamoDB)* "방금 채점된 두 건(빨간 박스 강조)이 **DynamoDB `Explore items`** 테이블에 `language`, `status=ACCEPTED`, `rds_synced` 플래그까지 즉시 기록된 모습입니다."
- **용어**:
  - `SQS` : Simple Queue Service, 비동기 메시지 큐

---

### STEP 04 · 장애 복원 · 보안 자동화 · 관측 & 알림 (`09:05` ~ `13:00`)

#### `p.20` STEP 04 위치 확인 : 장애 복원 · 보안 자동화 · 관측/알림 (20초)
- **키워드**: `DLQ & RDS 연속 채점 복원` · `3중 샌드박스 · SOAR` · `CW → SNS → Gmail`
- **멘트**: "마지막 STEP 04는 **장애 복원, 보안 자동화, 그리고 실시간 관측·알림 구조**입니다. 먼저 DLQ 격리와 RDS 장애 중에도 멈추지 않는 연속 채점·자동 동기화를 보고, 이어서 3중 샌드박스와 SOAR 자동 차단, 마지막으로 CloudWatch에서 SNS를 거쳐 운영자 이메일로 이어지는 실시간 경보 흐름을 차례로 확인하겠습니다."
- **용어**:
  - `DLQ` : Dead-Letter Queue, 실패 격리 큐
  - `RDS` : Relational Database Service, 관계형 데이터베이스
  - `SOAR` : Security Orchestration, Automation and Response, 보안 자동 대응
  - `CW` : CloudWatch, 통합 관제
  - `SNS` : Simple Notification Service, 실시간 알림 서비스

#### `p.21` 11. 장애 복원 ① : 실패 작업 격리(DLQ) & Redrive(재투입 복구) (35초)
- **키워드**: `SQS 최대 2회 재시도(maxReceiveCount=2)` · `DLQ 격리` · `Redrive(재투입) 100% 복구`
- **멘트**: "Lambda가 SQS에서 채점 작업을 꺼내 처리하다가 에러가 나면, SQS는 최대 `2`번까지 자동으로 재시도합니다. 만약 **2회 연속 실패**하면, 같은 문제 작업이 큐 앞을 막아 다른 정상 채점까지 지연시키는 것을 방지하기 위해 즉시 **DLQ(실패 격리 큐)**로 빼돌립니다. 이후 원인을 해결하고 콘솔이나 관리자 화면에서 `Redrive`(재투입)를 실행하면 격리돼 있던 작업이 본 큐로 돌아가 유실 없이 정상 `ACCEPTED`로 복구됩니다."
- **용어**:
  - `SQS` : Simple Queue Service, 비동기 메시지 큐
  - `DLQ` : Dead-Letter Queue, 실패 격리 큐

#### `p.22` 12. 장애 복원 ② : RDS 장애 시 Degraded Mode(임시 우회) 무중단 채점 (40초)
- **키워드**: `Circuit Breaker(회로 차단기) 25s` · `TTLCache + DynamoDB 연속 채점` · `rds_synced 자동 동기화`
- **멘트**: "핵심 안정성 장치인 **RDS 무중단 연속 채점 모드**입니다. DB 점검이나 일시 단절이 감지되면 **Circuit Breaker(회로 차단기)**가 25초간 작동해 대기 지연을 막고, 즉시 **TTLCache(만료 캐시)와 DynamoDB 기반 Degraded Mode(연속 동작 모드)**로 전환됩니다. 덕분에 **DB 점검 중에도 문제 조회와 채점이 중단 없이 통과**하며, 복구 시 백그라운드 워커가 미반영(`rds_synced=false`) 이력을 자동 동기화합니다."
- **용어**:
  - `RDS` : Relational Database Service, 관계형 데이터베이스
  - `DB` : Database, 데이터베이스

#### `p.23` 13. 3중 보안 샌드박스 & SOAR(보안 위반 자동 차단) (35초)
- **키워드**: `1차 AST · 2차 rlimit · 3차 격리` · `3회 누적 → EventBridge → SOAR` · `60초 403`
- **멘트**: "보안은 예방부터 자동 차단까지 폐루프로 연결했습니다. Lambda 내부에서 **1차 AST 구문 분석**, **2차 OS 리소스 제한**(CPU·메모리 256MB·파일 1MB), **3차 독립 서브프로세스**로 실행합니다. 여기에 `SECURITY_BLOCKED`(보안 차단)가 3회 누적되면 EventBridge가 **SOAR Lambda**를 실행해 4번째 요청부터 60초간 `403` 차단으로 계정을 보호합니다."
- **용어**:
  - `SOAR` : Security Orchestration, Automation and Response, 보안 자동 대응
  - `AST` : Abstract Syntax Tree, 추상 구문 트리
  - `OS` : Operating System, 운영체제
  - `CPU` : Central Processing Unit, 중앙처리장치

#### `p.24` 14. 운영 기능 : 공유 Rate Limit(429) & 출제 자동 검증 (15초 · *단축 시 10초*)
- **키워드**: `공유 Rate Limit(429, 요청 한도 초과)` · `Workflow Lambda 출제 자동 검증`
- **멘트**: "다중 EC2 환경에서도 **DynamoDB 공유 카운터**로 분당 20회 요청 한도(`429`)를 일관되게 적용하고, 신규 문제는 Workflow Lambda 검증을 통과해야만 `PUBLISHED`(공개)로 전환됩니다."
- **용어**:
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버

#### `p.25` 15. 관측성 ① : CloudWatch 통합 대시보드 & Logs Insights 실시간 분석 (15초)
- **키워드**: `CW` · `Logs Insights 실시간 분석`
- **멘트**: "EC2 CPU부터 Lambda 호출·정답·시간초과·보안차단 지표까지 **CloudWatch(통합 관제) 단일 대시보드**에 모았고, `Logs Insights`로 언어별 판정 분포를 즉시 분석합니다."
- **용어**:
  - `CW` : CloudWatch, 통합 관제
  - `EC2` : Elastic Compute Cloud, 가상 웹 서버
  - `CPU` : Central Processing Unit, 중앙처리장치

#### `p.26` 15. 관측성 ② : 보안 위반 1건 발생 → CloudWatch 경보 → SNS Gmail 수신 (20초)
- **키워드**: `MetricFilter >= 1` · `OK → ALARM` · `SNS(실시간 알림) → Gmail 수신`
- **멘트**: "보안 차단 로그가 단 1건만 기록돼도 CloudWatch Alarm이 `ALARM` 상태로 전환되어, **SNS를 통해 관리자 메일로 즉시 경보 메일**이 발송됩니다."
- **용어**:
  - `SNS` : Simple Notification Service, 실시간 알림 서비스

#### `p.27` 16. IaC · 비밀키 분리 · 운영 최적화 (35초)
- **키워드**: `CFN 2-스택 + SSM 비밀키 분리` · `S3 수명주기 · 단일 NAT` · `백 데이터 · 권한 분리 · 34/34 통과`
- **멘트**: "마지막으로 인프라와 운영 최적화입니다. 먼저 **17개 AWS 서비스 전체를 CloudFormation 2-스택(IaC)**으로 코드화해 언제든 동일 환경으로 재배포할 수 있게 했고, DB 비밀번호나 API 키 같은 민감 정보는 코드에 넣지 않고 **SSM Parameter Store로 분리**했습니다. 또한 **S3 감사 로그 30일·임시 파일 1일 자동 삭제 수명주기**와 **개발 환경 단일 NAT** 구성으로 불필요한 과금을 줄였습니다. 기능 면에서도 `seed_demo_data.py` 백 데이터 사전 적재, `is_admin` 관리자 권한 분리, 그리고 **단위 테스트 34/34 통과**까지 모두 검증을 마쳤습니다. 이제 마지막 STEP 04 실증 영상을 보시겠습니다."
- **용어**:
  - `IaC` : Infrastructure as Code, 코드형 인프라
  - `CFN` : CloudFormation, 인프라 자동화 템플릿
  - `SSM` : Systems Manager Parameter Store, 비밀키·설정 저장소
  - `S3` : Simple Storage Service, 객체 스토리지
  - `NAT` : Network Address Translation, 아웃바운드 게이트웨이

#### `p.28` ▶ [영상 ④] 실증 시연 ④ : 대회/표절 · RDS 25초 장애 복구 · SOAR · CloudWatch & Gmail (41초)
> 재생 파일: [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) *(40.6s)*
- **보이스오버**:
  - *(0~9초 ICPC & 표절 100% 탐지)* "사전 적재된 **실시간 ICPC 스코어보드**에 이어, 변수명이나 주석을 바꿔도 코드 구조(AST)가 같으면 **`P1` 표절 의심 3쌍(100%)으로 즉시 탐지**하는 화면입니다."
  - *(9~17초 RDS 25초 장애 연속 채점)* "다음으로 **RDS 장애 시뮬레이션을 실행하면 `ONLINE` 상태가 `DEGRADED(Circuit OPEN 25s)`로 전환**되지만, 문제 열람과 채점은 중단 없이 계속 진행됩니다."
  - *(17~31초 보안 차단 & CloudWatch 경보)* "`os.system` 위험 코드를 제출해 `SECURITY_BLOCKED`로 차단되면 **CloudWatch 대시보드에 집계되고 경보가 즉시 `경보 상태(ALARM)`로 전환**됩니다."
  - *(31~41초 Gmail 수신함 & 상세)* "마지막으로 개인 메일을 가린 **실제 Gmail 수신함 최상단에 `ALARM` 및 `SOAR` 차단 알림 메일이 도착**해 있고, 본문에서 `OK -> ALARM` 상태 전환까지 확인하실 수 있습니다."
- **용어**:
  - `RDS` : Relational Database Service, 관계형 데이터베이스
  - `SOAR` : Security Orchestration, Automation and Response, 보안 자동 대응
  - `ICPC` : International Collegiate Programming Contest, 국제 대학생 프로그래밍 경시대회
  - `CW` : CloudWatch, 통합 관제

---

### 마무리 & Q&A (`12:43` ~ `13:00`+)

#### `p.29` Thank you! (15초)
- **멘트**: "정리하면 이 프로젝트는 코드 채점 기능 위에 **경계 보안·다중 분산·비동기 격리·무중단 장애 복원·자동 관제 알림**까지 전 과정을 CloudFormation(코드형 인프라)으로 완성한 AWS 클라우드 아키텍처입니다. 경청해 주셔서 감사합니다. 질문 받겠습니다."
- **용어**:
  - `AWS` : Amazon Web Services, 아마존 웹 서비스

---

## 3. 예상 질의응답 Q&A 40선 *(분류별 · 난이도별 · 평가기준 연동)*

> 기존 Q1~Q34에서 **비슷한 질문은 합치고(34개 → 31개)**, 평가 기준에 맞춰 **새 질문 9개를 추가**해 총 **40문항**으로 재정리했습니다.

### 3-1. 이렇게 보세요

| 표시 | 의미 |
| :--- | :--- |
| ★ | **기본**: 구조를 이해했는지 확인하는 질문. 한 줄 답만 해도 통과 |
| ★★ | **심화**: 왜 그렇게 설계했는지 묻는 질문. 한 줄 답 + 말로 풀기 |
| ★★★ | **압박**: 약점·한계·트레이드오프를 찌르는 질문. 인정 → 이유 → 대안 순서로 답변 |

| 평가 항목 (`교수님 공지 p.3`) | 배점 | 아래 질문에서 `[태그]`로 표시 |
| :--- | :---: | :--- |
| 서비스의 수 | 25 | `[수]` |
| 서비스의 적절성 | 25 | `[적절]` |
| 서비스의 완성도 | 20 | `[완성]` |
| 서비스 간 연계도 | 20 | `[연계]` |
| 시연 여부 | 10 | `[시연]` |

### 3-2. 분류 목차

| 분류 | 주제 | 문항 |
| :---: | :--- | :--- |
| **A** | 전체 구조 · 서비스 선택 | Q1 ~ Q6 |
| **B** | 네트워크 · 경계 보안 | Q7 ~ Q11 |
| **C** | 채점 파이프라인 (SQS · Lambda) | Q12 ~ Q17 |
| **D** | 데이터 · 정합성 · 인증 | Q18 ~ Q23 |
| **E** | 코드 실행 보안 · 자동 대응 | Q24 ~ Q28 |
| **F** | 확장 · 장애 복원 · 관측 | Q29 ~ Q34 |
| **G** | IaC · 운영 · 비용 · 시연 | Q35 ~ Q40 |

### 3-3. 답변 공식 (모든 문항 공통)

> **① 한 줄 답 → ② 이유 1~2개 → ③ 보여줄 화면(페이지/영상) → ④ 확장 방향** 순서로 말하면 30초 안에 끝납니다.
> ★★★ 압박 질문은 **"맞습니다(인정) → 그래서 이렇게 막았습니다(이유) → 운영에서는 이렇게 바꿉니다(대안)"** 순서로 답하세요.

---

### A. 전체 구조 · 서비스 선택

#### Q1. 서비스 17개를 썼는데 개수 채우기용은 아닌가요? 하나 빼면 어떻게 되나요? `[수][적절]` ★
- **한 줄 답**: 모두 **보안 · 분산 · 격리 · 저장 · 관제** 중 하나의 필수 역할을 맡고 있어서, 빼면 바로 구멍이 생깁니다.
- **말로 하기**: "예를 들어 WAF를 빼면 SQL 공격이 앱까지 들어오고, SQS를 빼면 채점 폭주 때 웹 서버가 멈추고 실패 작업이 사라집니다. Secrets Manager를 빼면 비밀번호를 코드에 넣어야 하고, EventBridge·SOAR를 빼면 반복 공격자를 사람이 막아야 합니다."
- **보여줄 곳**: `p.3`, `p.4`
- **꼬리질문 대비**: "그럼 가장 빼도 되는 건?" → "서비스 자체보다 개발환경의 단일 NAT 같은 **비용 옵션**이지, 기능 서비스는 없습니다."

#### Q2. 사용자가 제출 버튼을 누른 뒤 결과가 RDS에 저장되기까지 어떤 서비스를 거치나요? `[연계]` ★
- **한 줄 답**: `API Gateway → WAF → ALB → EC2 → DynamoDB(PENDING) → SQS → Lambda → DynamoDB(결과) → EC2 동기화 → RDS` 순서입니다.
- **말로 하기**: "EC2는 채점을 기다리지 않고 SQS에 작업만 넣고 바로 응답합니다. Lambda가 채점해서 DynamoDB에 결과를 직접 쓰고, 나중에 EC2가 RDS에 반영해서 대회 순위와 표절 통계를 만듭니다."
- **보여줄 곳**: `p.4`, `p.16`, 영상 ③
- **꼬리질문 대비**: "중간에 끊기면?" → Q13(중복·재시도), Q15(DLQ) 참고

#### Q3. 채점을 왜 EC2 Docker나 ECS가 아니라 Lambda로 했나요? `[적절]` ★★
- **한 줄 답**: **호출마다 독립된 격리 환경**이 필요하고, 안 쓸 때는 **비용이 0원**이며, **동시 실행 수를 정밀하게 제한**할 수 있어서입니다.
- **말로 하기**: "웹 서버 EC2 안에서 사용자 코드를 돌리면 서버와 커널을 공유하게 됩니다. Lambda는 호출마다 별도의 초경량 가상머신(Firecracker)에서 실행되고, 큐와 연결해 동시 실행 수를 4개씩으로 정확히 묶을 수 있습니다."
- **보여줄 곳**: `p.3`, `p.15`
- **확장 방향**: C/C++·Java 같은 컴파일 언어는 Lambda 컨테이너 이미지(ECR) 또는 ECS Fargate를 같은 SQS에 연결하면 됩니다.

#### Q4. Elastic Beanstalk 같은 관리형 서비스 대신 직접 구성한 이유는 무엇인가요? `[적절]` ★★
- **한 줄 답**: 이 과제의 목적이 **구조를 직접 설계해서 보여주는 것**이라, 각 계층(VPC·ALB·ASG·SQS)을 **CloudFormation 코드로 하나씩 명시**했습니다.
- **말로 하기**: "Beanstalk는 편리하지만 내부 구성이 숨겨집니다. 저는 보안 경계, 서브넷 3계층, 동시성 제한, 알람을 전부 템플릿에 드러내서 재현 가능하게 만드는 쪽을 택했습니다."
- **보여줄 곳**: `p.5`, `p.27`

#### Q5. 이 시스템을 상용 서비스로 키운다면 무엇을 바꾸시겠어요? `[적절]` ★★
- **한 줄 답**: **① CloudFront + 인증서(HTTPS) ② RDS Multi-AZ + RDS Proxy ③ 컴파일 언어용 컨테이너 워커 ④ 서비스별 최소 권한 IAM + KMS** 네 가지입니다.
- **말로 하기**: "지금 4계층 구조는 그대로 두고 앞단과 데이터, 권한 세분화만 단계적으로 올리면 됩니다. 이미 서브넷과 보안그룹이 분리돼 있어서 구조 재설계는 필요 없습니다."
- **보여줄 곳**: `p.4`, `p.27`

#### Q6. 이 주제(온라인 코드 채점)를 고른 이유와 이 프로젝트에서 가장 어려웠던 점은 무엇인가요? `[완성]` ★
- **한 줄 답**: **"사용자가 낸 코드를 안전하게 실행한다"**는 문제가 클라우드의 **격리·비동기·관제**를 한꺼번에 보여주기 좋아서 골랐습니다.
- **말로 하기**: "가장 어려웠던 건 실제 AWS에 올렸을 때 나타난 문제들입니다. Node.js Lambda의 인자 충돌로 작업이 DLQ에 쌓인 것을 찾아 고치고 재투입으로 복구한 경험이 가장 기억에 남습니다."
- **보여줄 곳**: `p.18`

---

### B. 네트워크 · 경계 보안

#### Q7. CloudFront 없이 API Gateway를 앞에 둔 이유는 무엇인가요? `[적절]` ★
- **한 줄 답**: **도메인·인증서 없이도 관리형 HTTPS와 요청 속도 제한, 비밀 헤더 주입**을 한 번에 구성할 수 있어서입니다.
- **말로 하기**: "API Gateway는 만들면 바로 HTTPS 주소가 나오고, 백엔드로 갈 때 `X-Origin-Verify` 비밀 헤더를 자동으로 붙입니다. 요청 속도 제한도 스테이지에서 걸 수 있습니다. 상용에서는 이 앞에 CloudFront만 추가하면 됩니다."
- **보여줄 곳**: `p.4`, `p.9`

#### Q8. API Gateway에서 ALB로 가는 구간의 보안은 어떻게 하나요? 우회해서 ALB로 직접 들어오면요? `[연계]` ★★
- **한 줄 답**: ALB가 **비밀 헤더가 정확히 맞는 요청만** 통과시키고, 직접 접근은 **`403`**으로 막습니다.
- **말로 하기**: "비밀 헤더 값은 Secrets Manager에서 관리하고, ALB 리스너 규칙이 그 값을 검사합니다. 그래서 ALB 주소를 알아내도 정문을 거치지 않으면 들어올 수 없습니다. 영상에서 ALB 직접 호출이 403 나오는 것을 보여드렸습니다."
- **보여줄 곳**: `p.9`, 영상 ②

#### Q9. VPC를 Public / Private App / Private DB 3계층으로 나눈 이유와, RDS는 Single-AZ인데 서브넷은 왜 2개 AZ에 두었나요? `[적절]` ★
- **한 줄 답**: **인터넷에 노출되는 것과 안 되는 것을 물리적으로 분리**했고, RDS 규격상 서브넷 그룹은 **2개 AZ가 필수**여서입니다.
- **말로 하기**: "ALB와 NAT만 Public에 있고 EC2는 공인 IP가 없는 Private에, RDS는 인터넷 경로 자체가 없는 DB 서브넷에 있습니다. DB 서브넷을 이미 두 AZ에 만들어 두었기 때문에 `MultiAZ` 옵션만 켜면 바로 고가용성으로 전환됩니다."
- **보여줄 곳**: `p.8`, 영상 ①

#### Q10. 코드 제출 경로(`/api/submit`)를 WAF의 SQL 공격 검사에서 제외했는데 보안은 괜찮나요? `[완성]` ★★★
- **한 줄 답**: 정상 소스코드 안의 `SELECT`·따옴표가 **오탐**되어서 제외했고, 대신 **데이터 계층·실행 계층·요청 제한** 3곳에서 보완했습니다.
- **말로 하기**: "맞습니다, 그 경로는 SQL 시그니처 검사를 빼야 학생 코드가 정상 제출됩니다. 그래서 ① DB는 100% 파라미터 바인딩 ② 코드 실행은 Lambda 3중 샌드박스 ③ WAF IP 요청 제한(60초 1,500건)은 그대로 적용해서 책임을 나눴습니다."
- **보여줄 곳**: `p.10`, `p.23`

#### Q11. 개발환경에서 NAT를 1개만 쓰면 그 AZ가 죽을 때 단일 장애점 아닌가요? `[적절]` ★★★
- **한 줄 답**: 맞습니다. 비용 때문에 개발용은 1개로 두었고, **운영 환경(`Environment=prod`)에서는 NAT가 2개로 자동 분리**되도록 템플릿에 조건을 넣어 두었습니다.
- **말로 하기**: "중요한 S3·DynamoDB 통신은 NAT가 아니라 무료 VPC Gateway Endpoint로 직접 연결돼 있어서 영향이 적습니다. 템플릿에 `IsProd` 조건과 두 번째 NAT가 이미 정의돼 있어 파라미터 하나만 바꾸면 적용됩니다."
- **보여줄 곳**: `p.8`, `p.27`

---

### C. 채점 파이프라인 (SQS · Lambda)

#### Q12. Lambda 동시성을 4+4+2로 나눈 근거는 무엇인가요? `[완성]` ★★
- **한 줄 답**: 계정 한도 `10`을 **Python 4 · JS 4 · 예비 2**로 나눠서, **한쪽이 폭주해도 다른 쪽과 실시간 실행·보안 대응이 안 막히게** 했습니다.
- **말로 하기**: "각 SQS 연결에 최대 동시 실행 4개를 걸고, 나머지 2개는 비워둡니다. 그 2개가 사용자가 누르는 즉시 실행(Run)과 보안 자동 차단 Lambda 몫입니다."
- **보여줄 곳**: `p.15`, 영상 ③

#### Q13. SQS는 같은 메시지가 두 번 올 수 있는데 결과가 중복 반영되지 않나요? 왜 FIFO가 아니라 Standard인가요? `[완성]` ★★
- **한 줄 답**: **DynamoDB 조건부 쓰기**로 처음 한 번만 반영하고, 채점은 순서가 중요하지 않아 **빠르고 저렴한 Standard 큐**를 택했습니다.
- **말로 하기**: "상태가 `PENDING`일 때만 결과를 쓰도록 조건을 걸어서, 같은 메시지가 다시 와도 덮어쓰지 않고 정확히 1회만 반영됩니다. 사용자별 제출 순서가 서로 영향을 주지 않으니 FIFO의 순서 보장은 필요 없습니다."
- **보여줄 곳**: `p.15`, `p.16`

#### Q14. 채점 Lambda를 VPC 안이 아니라 밖(Non-VPC)에 둔 이유는 무엇인가요? `[적절]` ★★
- **한 줄 답**: 사용자 코드가 돌아가는 곳에서 **내부 DB·EC2로 가는 네트워크 길 자체를 없애려고** 밖에 두었고, 시작도 더 빠릅니다.
- **말로 하기**: "VPC 밖이라 RDS나 내부 EC2에 닿을 경로가 아예 없습니다. 결과 저장과 테스트케이스 조회만 권한(IAM)으로 DynamoDB와 S3에 접근합니다."
- **보여줄 곳**: `p.3`, `p.16`

#### Q15. 실패한 작업이 DLQ에 많이 쌓이면 어떻게 알고 복구하나요? 재투입하면 이미 처리된 것과 충돌하지 않나요? `[완성]` ★★★
- **한 줄 답**: DLQ에 1건만 들어가도 **CloudWatch 알람이 이메일로 알려주고**, 재투입은 **`PENDING`인 것만 갱신**해서 충돌이 없습니다.
- **말로 하기**: "큐 적체와 DLQ 메시지 수에 각각 알람이 걸려 있습니다. 원인을 고친 뒤 Redrive 하면 아직 처리 안 된 작업만 결과가 반영되고, 이미 끝난 건 조건 때문에 무시됩니다."
- **보여줄 곳**: `p.18`, `p.21`

#### Q16. 사용자가 제출하고 브라우저를 닫아도 결과가 저장되나요? `[완성]` ★
- **한 줄 답**: **네.** 화면 조회와 채점·저장은 별개 경로라서 창을 닫아도 끝까지 처리됩니다.
- **말로 하기**: "브라우저는 진행 상태를 보여주려고 조회만 하고, 실제 채점과 저장은 SQS → Lambda → DynamoDB에서 독립적으로 끝납니다. 나중에 EC2가 RDS에도 반영합니다."
- **보여줄 곳**: `p.16`, `p.22`

#### Q17. 누가 일부러 제출을 계속 보내서 비용·자원을 소모시키면 어떻게 막나요? `[완성]` ★★★
- **한 줄 답**: **다섯 겹 제한**으로 막습니다. WAF IP 제한 → API 속도 제한 → 사용자별 분당 20회 → Lambda 동시 4개 → 실행 3초·메모리 제한.
- **말로 하기**: "한 사용자가 아무리 보내도 분당 20회 이후는 `429`로 막히고, 큐로 들어간 작업도 동시에 4개씩만 처리되며 한 건당 시간과 메모리도 제한됩니다. 악성 코드를 반복하면 SOAR가 계정을 일정 시간 차단합니다."
- **보여줄 곳**: `p.10`, `p.15`, `p.23`

---

### D. 데이터 · 정합성 · 인증

#### Q18. DynamoDB와 RDS를 둘 다 쓰는 이유가 뭔가요? 하나로 합치면 안 되나요? `[적절]` ★★
- **한 줄 답**: **빠른 판정 기록은 DynamoDB**, **순위·표절처럼 조인과 정렬이 필요한 데이터는 RDS**로 역할을 나눠서 둘의 장점을 모두 취했습니다.
- **말로 하기**: "채점 Lambda가 VPC 밖이라 DB에 직접 못 붙으니 DynamoDB가 맞고, 대회 순위의 패널티 계산이나 표절 쌍 조회는 SQL이 훨씬 정확합니다. 덕분에 RDS가 멈춰도 DynamoDB로 채점을 이어갈 수 있습니다."
- **보여줄 곳**: `p.16`, `p.22`, `p.24`

#### Q19. DynamoDB에서 RDS로 비동기 동기화하면 방금 채점한 결과가 순위에 늦게 반영되지 않나요? `[연계]` ★★★
- **한 줄 답**: 맞습니다, 순위는 **짧은 지연 후 반영(최종 일관성)** 됩니다. 단, **개별 제출 결과는 DynamoDB를 직접 읽어서 즉시** 보입니다.
- **말로 하기**: "사용자가 보는 제출 결과는 원본인 DynamoDB에서 바로 가져옵니다. 순위·통계만 동기화 후 갱신되는데, 쓸 때 `ON DUPLICATE KEY UPDATE`를 써서 여러 EC2가 동시에 동기화해도 중복 합산이 생기지 않습니다."
- **보여줄 곳**: `p.16`, `p.22`

#### Q20. EC2가 여러 대인데 로그인과 요청 제한은 어떻게 공유되나요? `[완성]` ★
- **한 줄 답**: **로그인은 JWT 토큰**, **요청 제한은 DynamoDB 공유 카운터**라서 어느 EC2로 가도 똑같이 동작합니다.
- **말로 하기**: "토큰 서명 키를 Secrets Manager에서 모든 EC2가 같이 받기 때문에 1a가 발급한 토큰을 1b도 검증합니다. 분당 20회 카운터는 DynamoDB에서 원자적으로 올리므로 서버를 바꿔도 우회할 수 없습니다."
- **보여줄 곳**: `p.11`, `p.24`

#### Q21. 비밀번호와 DB 암호 같은 민감 정보는 어떻게 보호하나요? `[완성]` ★
- **한 줄 답**: 사용자 비밀번호는 **해시로 저장**하고, DB 암호·토큰 키는 **Secrets Manager로 코드 밖에 분리**했습니다.
- **말로 하기**: "코드와 CloudFormation 템플릿에는 비밀값이 한 글자도 없고, EC2는 부팅할 때 IAM 권한으로 받아옵니다."
- **보여줄 곳**: `p.8`, 영상 ①

#### Q22. 자동 확장으로 EC2가 6대까지 늘어나면 작은 RDS(최대 연결 66개)가 감당하나요? `[완성]` ★★
- **한 줄 답**: EC2당 연결을 `8개`로 제한해 **최대 `6×8=48 < 66`**이고, 폭주는 **동시 요청 64건 제한(503)**과 **Circuit Breaker**로 막습니다.
- **말로 하기**: "최대로 늘어도 48개만 쓰니까 관리 작업용 여유 연결 18개가 남습니다. 그 이상의 급증은 DB에 닿기 전에 앞단에서 거절합니다."
- **보여줄 곳**: `p.4`, `p.12`

#### Q23. 관리자가 새 문제를 등록할 때 바로 공개하지 않고 검증 단계를 거치는 이유는 무엇인가요? `[적절]` ★★
- **한 줄 답**: **불량 문제(오타·무한루프)가 대회에 공개되는 사고를 막으려고** 비공개 `VALIDATING` → Lambda 검증 → 통과해야 `PUBLISHED`로 만듭니다.
- **말로 하기**: "문제 파일을 S3에 올리면 상태가 비공개 검증 중이 되고, Workflow Lambda가 정답 코드를 실제 채점 환경으로 돌려 통과한 것만 공개합니다. 실패하면 격리(`QUARANTINED`)해서 참가자 통계가 오염되지 않습니다."
- **보여줄 곳**: `p.3`, `p.19`

---

### E. 코드 실행 보안 · 자동 대응

#### Q24. 3중 샌드박스는 구체적으로 무엇이고 어떻게 서로 보완하나요? `[완성]` ★★
- **한 줄 답**: **① 실행 전 구문 검사(AST) → ② 커널 자원 제한(rlimit) → ③ 비밀값이 제거된 별도 프로세스 → ④ VM·네트워크 격리**의 겹겹이 방어입니다.
- **말로 하기**: "먼저 위험한 문법을 실행 전에 걸러내고, 통과해도 CPU 시간·메모리·프로세스 수를 커널이 강제로 제한합니다. 실행 프로세스에는 AWS 자격증명 환경변수를 아예 주지 않아서 훔쳐갈 것도 없습니다."
- **보여줄 곳**: `p.23`, 영상 ④

#### Q25. 문자열 조합이나 난독화로 AST 검사를 우회할 수 있지 않나요? `[완성]` ★★★
- **한 줄 답**: 맞습니다. 그래서 AST를 **유일한 방어선으로 두지 않았고**, 우회돼도 **피해가 성립하지 않게** 뒤쪽 방어를 겹쳤습니다.
- **말로 하기**: "AST는 명백한 위험을 실행 전에 빨리 걸러 자원을 아끼는 1차 필터입니다. 뚫려도 자격증명이 없고, VPC 밖이라 내부망이 없으며, 커널 제한과 VM 경계에 갇히고, 반복하면 SOAR가 계정을 차단합니다."
- **보여줄 곳**: `p.23`

#### Q26. 위반 3회 차단을 EC2나 Lambda에서 바로 하지 않고 EventBridge → SOAR로 분리한 이유는? `[연계]` ★★
- **한 줄 답**: **채점 기능과 보안 대응의 책임을 분리**하고, **언어가 달라도 한 곳에서 집계**하기 위해서입니다.
- **말로 하기**: "Python·JS Lambda마다 차단 코드를 넣으면 중복이고 장애도 섞입니다. 채점기는 위반 이벤트만 던지고 끝내고, 전용 SOAR Lambda가 3회를 판정해 차단하고 SNS로 알립니다. 나중에 WAF IP 차단 같은 후속 동작도 붙이기 쉽습니다."
- **보여줄 곳**: `p.23`, 영상 ④

#### Q27. 영상의 `os.system` 차단과 `ALARM` 메일은 실제 동작인가요, 연출인가요? `[시연]` ★★
- **한 줄 답**: **실제 동작입니다.** 위험 코드 제출 → `SECURITY_BLOCKED` → CloudWatch 경보(`OK → ALARM`) → SNS 메일 순서로 실제 AWS에서 나온 화면입니다.
- **말로 하기**: "경보 목록에서 `online-judge-security-blocked`가 경보 상태로 바뀌었고, 같은 시각 Gmail 수신함에 AWS 알림이 도착한 것을 확인할 수 있습니다. 개인 메일은 가려서 녹화했습니다."
- **보여줄 곳**: 영상 ④

#### Q28. 사용자 코드를 아예 실행하지 않는 방식(정적 분석만)은 왜 안 쓰나요? `[적절]` ★★
- **한 줄 답**: 채점은 **정확한 입출력과 시간 측정이 필요해 실제 실행이 불가피**하고, 그래서 정적 검사 + 격리 실행을 병행합니다.
- **말로 하기**: "정적 분석만으로는 정답 여부와 시간 초과를 판단할 수 없습니다. 그래서 실행은 하되 실행 환경을 최대한 가둬서 위험을 없앴습니다."
- **보여줄 곳**: `p.23`

---

### F. 확장 · 장애 복원 · 관측

#### Q29. 자동 확장 정책이 CPU 기준과 응답지연 기준으로 두 개인 이유는? `[완성]` ★★
- **한 줄 답**: **CPU가 오르기 전에 응답이 먼저 느려지는 경우**를 잡기 위해 두 가지 신호를 모두 씁니다.
- **말로 하기**: "CPU 40% 유지 정책은 꾸준한 부하에, ALB 응답지연 1.5초 초과 시 즉시 2대 추가하는 정책은 순간 폭주에 대응합니다. 최소 2대에서 최대 6대까지 늘어납니다."
- **보여줄 곳**: `p.12`, 영상 ②

#### Q30. 새 EC2가 자동으로 뜰 때 코드와 설정은 사람 손 없이 어떻게 맞춰지나요? `[완성]` ★★
- **한 줄 답**: **Launch Template의 User Data**가 S3에서 배포 파일을 받아 설치·기동하고, 헬스체크를 통과하면 ALB에 자동 편입됩니다.
- **말로 하기**: "비밀값은 Secrets Manager에서 받아오고, 시드 데이터는 중복 안전하게 확인하므로 어떤 새 인스턴스가 떠도 기존과 똑같이 동작합니다."
- **보여줄 곳**: `p.5`, `p.12`

#### Q31. RDS가 끊겨도 채점이 계속된다는데, 그 사이 EC2가 교체돼도 데이터가 유지되고, 시연은 실제와 같은 경로인가요? `[시연]` ★★★
- **한 줄 답**: **유지됩니다.** 원본은 DynamoDB·S3에 있고, 시연의 25초 장애도 **실제 장애와 같은 Circuit Breaker 경로**를 탑니다.
- **말로 하기**: "RDS가 끊기면 회로가 열려 Degraded Mode로 바뀌고, 결과는 DynamoDB에 `rds_synced=false`로 쌓입니다. 복구되면 어느 EC2든 그 목록을 읽어 RDS에 반영합니다. 25초는 발표 시간에 맞춰 장애 길이만 짧게 정한 것입니다."
- **보여줄 곳**: `p.22`, 영상 ④

#### Q32. ALB 20회 분산 테스트가 정확히 10:10이 아니면 문제 있는 건가요? `[시연]` ★
- **한 줄 답**: **아닙니다.** 두 AZ의 EC2가 모두 정상일 때 요청이 **고르게 나뉘는 것**을 확인하는 테스트이고, 순간적으로 `9:11` 정도는 나올 수 있습니다.
- **말로 하기**: "ALB는 순서대로 나눠주지만 동시 요청과 다른 헬스체크가 섞이면 한두 건 차이가 날 수 있습니다. 중요한 건 1a와 1b 양쪽이 모두 응답한다는 점이고, Target Group에서 2대 모두 Healthy인 것도 함께 확인했습니다."
- **보여줄 곳**: `p.11`, 영상 ②

#### Q33. 어떤 지표를 모니터링하고 이상이 생기면 누가 어떻게 알게 되나요? `[연계]` ★★
- **한 줄 답**: **CloudWatch 알람 12개**(보안 차단·Lambda 오류·DLQ·큐 지연·ALB 5xx·ASG CPU 등)가 **SNS 이메일**로 운영자에게 알립니다.
- **말로 하기**: "대시보드에서 EC2 CPU, Lambda 호출·오류, 판정별 개수(AC·TLE·보안차단), ALB 요청을 한 화면에 봅니다. 임계값을 넘으면 알람이 바뀌고 SNS가 바로 메일을 보냅니다."
- **보여줄 곳**: `p.25`, `p.26`, 영상 ④

#### Q34. 부하·성능은 어떻게 검증했나요? `[시연]` ★★
- **한 줄 답**: **시연 화면의 부하 버튼**(CPU 부하, ALB 20회 동시, 요청 제한 429, DLQ 주입, RDS 장애)과 **자동 테스트 34개**로 검증했습니다.
- **말로 하기**: "사이트 안에서 각 시나리오를 직접 실행할 수 있게 만들어 두었고, 코드 레벨에서는 `pytest` 34개가 모두 통과합니다."
- **보여줄 곳**: `p.24`, `p.27`

---

### G. IaC · 운영 · 비용 · 시연

#### Q35. CloudFormation을 왜 2개 스택으로 나누었나요? `[완성]` ★★
- **한 줄 답**: **자주 안 바뀌는 네트워크**와 **자주 바뀌는 플랫폼**의 변경 주기가 달라서 분리했습니다.
- **말로 하기**: "1번 스택에 VPC·서브넷·NAT·Endpoint·S3를 두고 값을 내보내면, 2번 스택이 그 값을 가져다 서버·큐·Lambda·DB를 만듭니다. 그래서 앱 계층만 수정해도 네트워크와 S3 자산은 안전하게 유지됩니다."
- **보여줄 곳**: `p.5`, `p.27`, 영상 ①

#### Q36. 클라우드 비용을 줄이려고 한 설계는 무엇인가요? S3를 2개로 나눈 이유도 알려주세요. `[적절]` ★★
- **한 줄 답**: **무료 Gateway Endpoint · 수명주기 자동 삭제 · DynamoDB 온디맨드+TTL · 개발용 단일 NAT · 원클릭 정리 스크립트**입니다.
- **말로 하기**: "S3는 문제·배포 파일처럼 **오래 보관할 Assets**와 감사 로그·임시 파일처럼 **자동으로 지울 Logs**로 나눴습니다. 로그는 30일, 임시 파일은 1일 뒤 삭제됩니다. S3·DynamoDB 통신은 NAT 대신 무료 Endpoint로 가서 전송비가 들지 않습니다."
- **보여줄 곳**: `p.8`, `p.27`

#### Q37. 권한(IAM)은 최소 권한 원칙을 지켰나요? `[적절]` ★★★
- **한 줄 답**: Learner Lab 제약상 제공되는 **기본 역할**을 사용했고, 대신 **네트워크·보안그룹·비밀 분리**로 보완했으며 상용에서는 **서비스별 최소 권한 역할**로 쪼갭니다.
- **말로 하기**: "실습 계정에서는 새 IAM 역할 생성이 제한되어 있습니다. 그래서 EC2에는 공인 IP를 주지 않고, DB는 EC2 보안그룹에서만 3306을 열고, 채점 Lambda는 네트워크 경로를 없애는 방식으로 권한 범위를 줄였습니다. 상용에서는 EC2·채점·SOAR 역할과 KMS 키로 분리합니다."
- **보여줄 곳**: `p.27`

#### Q38. 데이터 유실이나 재해에 대한 대비는 어떻게 되어 있나요? `[완성]` ★★★
- **한 줄 답**: **채점 원본은 DynamoDB·S3에 다중 AZ로 저장**되고, 상용에서는 **RDS Multi-AZ·자동 백업**으로 확장합니다.
- **말로 하기**: "문제 파일은 S3 버전 관리로 보호되고 판정 기록은 DynamoDB에 먼저 남습니다. RDS가 멈춰도 기록이 사라지지 않고, 복구 후 자동 동기화됩니다. 상용 단계에서는 RDS를 Multi-AZ로 올려 자동 장애 조치와 백업을 적용할 계획입니다."
- **보여줄 곳**: `p.22`, `p.27`

#### Q39. 실제 AWS에 배포하면서 만난 문제와 해결 사례를 하나만 말씀해 주세요. `[수][시연]` ★★★
- **한 줄 답**: **Node.js Lambda 인자 충돌**과 **WAF 정상 코드 오탐** 두 가지를 실제 환경에서 찾아 해결했습니다.
- **말로 하기**: "Lambda가 세 번째 인자로 콜백 함수를 넘겨주는데 기존 코드가 이를 다른 값으로 받아 작업이 DLQ로 빠졌습니다. 함수인지 확인하는 안전장치를 넣고 Redrive로 유실 없이 복구했습니다. 또 정상 소스코드가 SQL 공격으로 오탐되어 제출 경로만 예외로 두고 DB·샌드박스에서 보완했습니다."
- **보여줄 곳**: `p.18`, `p.10`

#### Q40. 왜 이 영상들을 보여주는 건가요? 발표 시연의 구성은 어떻게 되어 있나요? `[시연]` ★
- **한 줄 답**: 구조 설명 직후 **실제 AWS 콘솔 증거**를 4단계로 보여드립니다. **① IaC·VPC → ② WAF·ALB·ASG → ③ Lambda·DynamoDB → ④ 장애·보안·알림**입니다.
- **말로 하기**: "슬라이드로 구조를 설명한 뒤 바로 해당 콘솔 화면으로 확인하는 방식이라서, 설계가 그림이 아니라 실제로 동작함을 증명합니다. 백 데이터는 미리 적재했고, 관리 화면에서 표절·순위도 볼 수 있습니다."
- **보여줄 곳**: 영상 ①~④

---

### 용어 정리 (Q&A 전체 공통)

| 약어 | 풀네임 | 한글 뜻 |
| :--- | :--- | :--- |
| `AWS` | Amazon Web Services | 아마존 웹 서비스 |
| `VPC` | Virtual Private Cloud | 가상 사설망 |
| `Non-VPC` | Non-Virtual Private Cloud | 가상 사설망 외부 |
| `AZ` | Availability Zone | 가용영역 |
| `EC2` | Elastic Compute Cloud | 가상 웹 서버 |
| `ALB` | Application Load Balancer | 트래픽 분산기 |
| `ASG` | Auto Scaling Group | 자동 확장 그룹 |
| `NAT` | Network Address Translation | 아웃바운드 게이트웨이 |
| `SPOF` | Single Point of Failure | 단일 장애점 |
| `WAF` | Web Application Firewall | 웹 방화벽 |
| `SQLi` | SQL Injection | SQL 삽입 공격 |
| `SQL` | Structured Query Language | 데이터베이스 질의어 |
| `API` | Application Programming Interface | 응용 프로그램 인터페이스 |
| `HTTPS` | Hypertext Transfer Protocol Secure | 암호화 통신 |
| `IP` | Internet Protocol | 인터넷 주소 |
| `SQS` | Simple Queue Service | 비동기 메시지 큐 |
| `DLQ` | Dead-Letter Queue | 실패 격리 큐 |
| `SNS` | Simple Notification Service | 실시간 알림 서비스 |
| `S3` | Simple Storage Service | 객체 스토리지 |
| `RDS` | Relational Database Service | 관계형 데이터베이스 |
| `DB` | Database | 데이터베이스 |
| `TTL` | Time To Live | 자동 만료 시간 |
| `JWT` | JSON Web Token | 인증 토큰 |
| `IAM` | Identity and Access Management | 접근 권한 관리 |
| `KMS` | Key Management Service | 암호화 키 관리 |
| `ECR` | Elastic Container Registry | 컨테이너 이미지 저장소 |
| `ECS` | Elastic Container Service | 컨테이너 관리 서비스 |
| `AST` | Abstract Syntax Tree | 추상 구문 트리 |
| `rlimit` | Resource Limit | 운영체제 자원 사용 제한 |
| `VM` | Virtual Machine | 가상 머신 |
| `SOAR` | Security Orchestration, Automation and Response | 보안 자동 대응 |
| `IaC` | Infrastructure as Code | 코드형 인프라 |
| `ICPC` | International Collegiate Programming Contest | 국제 대학생 프로그래밍 경시대회 |
| `AC` | Accepted | 정답 |
| `TLE` | Time Limit Exceeded | 시간 초과 |
| `CPU` | Central Processing Unit | 중앙처리장치 |

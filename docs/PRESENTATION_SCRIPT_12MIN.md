# Online Code Judge 13분 실전 발표 대본 (`Online_Code_Judge_발표용.html` 기준)

> **발표자 전용 화면(강추)**: [발표자_대본.html](file:///Users/hun/Online_Code_Judge/docs/%EB%B0%9C%ED%91%9C%EC%9E%90_%EB%8C%80%EB%B3%B8.html) · **예상 Q&A 40선 분리본**: [PRESENTATION_QNA_40.md](file:///Users/hun/Online_Code_Judge/docs/PRESENTATION_QNA_40.md)
> **발표 슬라이드**: [Online_Code_Judge_발표용.html](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표용.html) (총 `29`장 = 본 슬라이드 25장 + STEP 1~4 영상 4장) · [Online_Code_Judge_발표자료.pdf](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표자료.pdf)
> **목표 시간**: **약 13분** (구조 설명 약 10~11분 + 콘솔 영상 4편 **2분 2초**) + **Q&A 3분+**

---

## 0. 발표장 단축키 & 시간 조절

| 단축키 | 동작 |
| :--- | :--- |
| **`F`** | 전체화면 진입 / 해제 |
| **`→`** / **`←`** | 다음 / 이전 슬라이드 (**영상 슬라이드 진입 시 자동 재생**) |
| **`Space`** | 영상 슬라이드: **재생/일시정지** · 일반 슬라이드: **다음 슬라이드** |
| **`R`** | 현재 영상 **처음(0초)부터 다시 재생** |
| **하단 툴바** | `STEP 1~4 영상` 즉시 점프 (Q&A 증거 제시용) |

> **시간 조절**: 11분 내 단축 필요 시 `p.18`(JS Lambda 버그)과 `p.24`(운영 기능)를 한 문장(10초)으로 줄이고, **STEP 04(DLQ · RDS 연속 채점 · SOAR · SNS)와 영상 ④** 비중을 유지하세요.

## 1. 13분 전체 타임라인 (`p.1` ~ `p.29`)

| 구간 | 페이지 | 핵심 내용 & 삽입 영상 | 배정 시간 | 누적 |
| :--- | :---: | :--- | :---: | :---: |
| **도입** | `p.1` ~ `p.2` | 핵심 설계 목표 + 4단계 아키텍처 흐름 | 0분 45초 | `00:45` |
| **STEP 01** | `p.3` ~ `p.5` | 실행 계층 분리 · 운영 거버넌스 · 전체 AWS 아키텍처 | 1분 50초 | `02:35` |
| **▶ 영상 ①** | **`p.6`** | [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) (**CFN 2-스택 · VPC · Secrets · 웹앱**) | **24초** | **`02:59`** |
| **STEP 02** | `p.7` ~ `p.12` | VPC 3계층 · ALB 403 · WAFv2 · ALB 50:50 · ASG 2→6대 | 2분 25초 | `05:24` |
| **▶ 영상 ②** | **`p.13`** | [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) (**WAF 403 · ALB 50:50 · TG 2/2 Healthy · ASG**) | **29초** | **`05:53`** |
| **STEP 03** | `p.14` ~ `p.18` | SQS 분리 + Lambda `4+4+2` · DDB · 멀티 언어 100% · 버그 수정 | 1분 55초 | `07:48` |
| **▶ 영상 ③** | **`p.19`** | [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) (**SQS 3큐 · Lambda 동시성 4+4 · 채점 · DDB**) | **28초** | **`08:16`** |
| **STEP 04** | `p.20` ~ `p.27` | DLQ · RDS 연속 채점 · SOAR · 운영 · CW/SNS · IaC | 3분 05초 | `11:21` |
| **▶ 영상 ④** | **`p.28`** | [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) (**대회/표절 · RDS 25초 복구 · SOAR · Gmail**) | **41초** | **`12:02`** |
| **마무리** | `p.29` | 아키텍처 핵심 요약 + Q&A 시작 | 0분 15초 | **`12:17`** |

<details>
<summary>핵심 줄임용어(약어) 전체 사전 보기</summary>

| 약어 | 풀네임 & 의미 |
| :--- | :--- |
| `AWS / EC2` | Amazon Web Services / Elastic Compute Cloud (가상 웹 서버) |
| `IAM` | Identity and Access Management (접근 권한 관리) |
| `VPC / NAT` | Virtual Private Cloud (가상 사설망) / Network Address Translation |
| `ASG / TG` | Auto Scaling Group (자동 확장) / Target Group (대상 그룹) |
| `WAF / SQLi` | Web Application Firewall (웹 방화벽) / SQL Injection |
| `ALB / AZ` | Application Load Balancer (트래픽 분산기) / Availability Zone (가용영역) |
| `SQS / DLQ` | Simple Queue Service (비동기 큐) / Dead-Letter Queue (실패 격리 큐) |
| `RDS / DDB` | Relational Database Service (관계형 DB) / DynamoDB (NoSQL DB) |
| `SOAR` | Security Orchestration, Automation & Response (보안 자동 대응) |
| `AST` | Abstract Syntax Tree (추상 구문 트리) |
| `CW / SNS` | CloudWatch (통합 관제) / Simple Notification Service (실시간 알림) |
| `IaC / CFN` | Infrastructure as Code (코드형 인프라) / CloudFormation |
| `TTL / ENI` | Time To Live (자동 만료 시간) / Elastic Network Interface |
| `ACM / KMS` | AWS Certificate Manager (인증서) / Key Management Service (키 관리) |
| `ECS / ECR` | Elastic Container Service / Elastic Container Registry |
| `CDN / TPS` | Content Delivery Network / Transactions Per Second (초당 처리량) |
| `HTTPS / TLS` | Hypertext Transfer Protocol Secure / Transport Layer Security |
| `FIFO / ICPC` | First-In First-Out (선입선출) / 국제 대학생 프로그래밍 경시대회 |
| `AWS` | Amazon Web Services (아마존 웹 서비스) |
| `VPC` | Virtual Private Cloud (가상 사설망) |
| `Non-VPC` | Non-Virtual Private Cloud (가상 사설망 외부) |
| `AZ` | Availability Zone (가용영역) |
| `EC2` | Elastic Compute Cloud (가상 웹 서버) |
| `ALB` | Application Load Balancer (트래픽 분산기) |
| `ASG` | Auto Scaling Group (자동 확장 그룹) |
| `NAT` | Network Address Translation (아웃바운드 게이트웨이) |
| `SPOF` | Single Point of Failure (단일 장애점) |
| `WAF` | Web Application Firewall (웹 방화벽) |
| `SQLi` | SQL Injection (SQL 삽입 공격) |
| `SQL` | Structured Query Language (데이터베이스 질의어) |
| `API` | Application Programming Interface (응용 프로그램 인터페이스) |
| `HTTPS` | Hypertext Transfer Protocol Secure (암호화 통신) |
| `IP` | Internet Protocol (인터넷 주소) |
| `SQS` | Simple Queue Service (비동기 메시지 큐) |
| `DLQ` | Dead-Letter Queue (실패 격리 큐) |
| `SNS` | Simple Notification Service (실시간 알림 서비스) |
| `S3` | Simple Storage Service (객체 스토리지) |
| `RDS` | Relational Database Service (관계형 데이터베이스) |
| `DB` | Database (데이터베이스) |
| `TTL` | Time To Live (자동 만료 시간) |
| `JWT` | JSON Web Token (인증 토큰) |
| `KMS` | Key Management Service (암호화 키 관리) |
| `ECR` | Elastic Container Registry (컨테이너 이미지 저장소) |
| `ECS` | Elastic Container Service (컨테이너 관리 서비스) |
| `rlimit` | Resource Limit (운영체제 자원 사용 제한) |
| `VM` | Virtual Machine (가상 머신) |
| `IaC` | Infrastructure as Code (코드형 인프라) |
| `ICPC` | International Collegiate Programming Contest (국제 대학생 프로그래밍 경시대회) |
| `AC` | Accepted (정답) |
| `TLE` | Time Limit Exceeded (시간 초과) |
| `CPU` | Central Processing Unit (중앙처리장치) |

</details>

---

## 2. 슬라이드별 실전 대본 (`p.1` ~ `p.29`)

### 도입 (`00:00` ~ `00:45`)

#### `p.1` 표지 (15초)
**핵심 키워드**: `코드 실행 계층 격리` · `AWS(아마존 웹 서비스) 17개 서비스 4계층`

> 안녕하세요, `AWS 격리 샌드박스 기반 온라인 코드 채점 시스템`을 발표할 김채현입니다.
> 오늘은 **제출 코드를 네트워크·서버·실행 계층에서 어떻게 격리하고, DB 점검이나 보안 이벤트 중에도 중단 없이 동작하게 설계했는지** AWS 구조와 콘솔 영상 중심으로 설명드리겠습니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `AWS` : Amazon Web Services, 아마존 웹 서비스
- `DB` : Database, 데이터베이스

</details>

#### `p.2` 목차 : 오늘 살펴볼 4가지 흐름 (20초)
**핵심 키워드**: `① 실행 분리 & 설계` → `② 경계 보안 & 다중 분산` → `③ 비동기 큐 & 격리 채점` → `④ 장애 복원 & 보안·알림`

> 발표는 코드 제출 시 AWS 내부에서 흐르는 4단계 순서로 진행합니다.
> 실행 분리 배경, 경계 보안과 다중 분산, 비동기 큐 기반 채점, 마지막으로 장애 복원과 보안·알림 폐루프까지 보고, 각 단계 끝마다 **실제 AWS 관리 콘솔 영상 4편**으로 동작을 확인하겠습니다.

<details>
<summary>이 슬라이드 용어 (1개)</summary>

- `AWS` : Amazon Web Services, 아마존 웹 서비스

</details>

### STEP 01 · 설계 배경 & 전체 아키텍처 (`00:45` ~ `03:10`)

#### `p.3` 1. 왜 '실행 환경'을 웹 서버(EC2)에서 분리했나? (35초)
**핵심 키워드**: `EC2와 실행 분리` · `202 Accepted` · `SQS + Non-VPC Lambda`

> 첫 번째 핵심은 **웹 서버 EC2와 코드 실행 환경의 물리적 분리**입니다.
> 웹 서버는 인증과 조회처럼 안정적인 응답을 유지해야 하고, 채점 영역은 임의 코드를 실행하므로 독립 격리가 필수입니다.
> 그래서 **EC2는 요청을 받아 `202` 응답으로 빠르게 접수만** 하고, 실제 실행은 **비동기 메시지 큐 SQS 뒤의 VPC 밖 독립 Lambda(서버리스 컴퓨팅)**가 전담하도록 나누었습니다.

<details>
<summary>이 슬라이드 용어 (4개)</summary>

- `EC2` : Elastic Compute Cloud, 가상 웹 서버
- `SQS` : Simple Queue Service, 비동기 메시지 큐
- `Non-VPC` : Non-Virtual Private Cloud, 가상 사설망 외부
- `VPC` : Virtual Private Cloud, 가상 사설망

</details>

#### `p.4` 2. 실습실 계정(Learner Lab)의 제약을 AWS 조합으로 해결 (30초)
**핵심 키워드**: `표준 IAM LabRole 단일 재사용` · `API GW + WAFv2` · `Lambda 4+4+2`

> 이 시스템은 **AWS Academy Learner Lab 정책을 준수하면서도 상용 수준의 보안과 확장성**을 갖추도록 설계했습니다.
> 표준 권한 `LabRole` 중심으로 리소스를 통합했고, 즉시 HTTPS 암호화 통신을 제공하는 **API Gateway와 WAFv2** 조합을 채택했습니다.
> 또 Lambda 동시성 10슬롯을 **`4+4+2` 격벽으로 배분**하고, RDS 풀을 **EC2당 8개**로 산정해 안정성을 높였습니다.

<details>
<summary>이 슬라이드 용어 (6개)</summary>

- `AWS` : Amazon Web Services, 아마존 웹 서비스
- `IAM` : Identity and Access Management, 접근 권한 관리
- `API GW` : Application Programming Interface Gateway, API 관문
- `WAFv2` : Web Application Firewall v2, 웹 방화벽
- `RDS` : Relational Database Service, 관계형 데이터베이스
- `EC2` : Elastic Compute Cloud, 가상 웹 서버

</details>

#### `p.5` 3. 전체 AWS 아키텍처 한눈에 보기 (35초)
**핵심 키워드**: `17개 서비스 · 2-스택 IaC` · `API GW → WAF → ALB → EC2 → SQS → Lambda → DDB/RDS`

> 전체 AWS 아키텍처입니다.
> API Gateway와 WAF를 거친 정상 요청이 Public Subnet의 ALB를 통해 Private Subnet EC2 2대로 분산됩니다.
> 코드가 제출되면 EC2가 언어별 SQS로 보내고, **VPC 밖 Lambda**가 3중 샌드박스에서 채점해 **DynamoDB에 결과를 먼저 씁니다**.
> 이후 EC2가 RDS·S3와 동기화하고, 이벤트는 **EventBridge, SOAR, CloudWatch, SNS**로 연계됩니다.
> 실제 배포 화면을 보시겠습니다.

<details>
<summary>이 슬라이드 용어 (13개)</summary>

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

</details>

#### `p.6` ▶ [영상 ①] 실증 시연 ① : CloudFormation · VPC 3계층 · Secrets Manager & 웹 앱 (25초)
> 재생 파일: [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) *(24.0s · 진입 시 자동 재생)*

> **[0~6초 CloudFormation]** 실제 AWS 관리 콘솔입니다.
> 네트워크와 플랫폼 전체 17개 서비스·65개 리소스가 **CloudFormation(코드형 인프라)으로 일괄 자동 배포**된 상태입니다.
> **[6~13초 VPC 리소스 맵]** VPC 리소스 맵을 보면 두 가용영역(`1a`·`1b`)에 Public·App·DB **6개 서브넷**이 분리돼 있고, 오른쪽에 **NAT와 S3·DynamoDB VPC Endpoint**가 연결된 구조를 한눈에 확인할 수 있습니다.
> **[13~18초 Secrets Manager]** DB 비밀번호와 JWT 시크릿, 오리진 검증 토큰은 **Secrets Manager(비밀 관리 서비스)**에 코드 밖으로 분리 보관했습니다.
> **[18~24초 실배포 웹 앱]** 실제 배포된 Code Judge 사이트에도 사전 백 데이터(`23건`·`8문제`)가 적재된 상태로 바로 실행됩니다.

<details>
<summary>이 슬라이드 용어 (5개)</summary>

- `VPC` : Virtual Private Cloud, 가상 사설망
- `AWS` : Amazon Web Services, 아마존 웹 서비스
- `DB` : Database, 데이터베이스
- `S3` : Simple Storage Service, 객체 스토리지
- `EC2` : Elastic Compute Cloud, 가상 웹 서버

</details>

### STEP 02 · 경계 보안 & VPC 다중 서버 분산 (`03:10` ~ `06:18`)

#### `p.7` STEP 02 위치 확인 : 경계 보안 & VPC 다중 서버 (20초)
**핵심 키워드**: `앞단 경계(API GW·WAF)` · `VPC 3계층` · `ALB + Multi-AZ ASG`

> 두 번째 흐름은 전체 아키텍처 중 빨간 박스로 표시된 **앞단 경계와 네트워크 계층**입니다.
> 이 구간에서는 크게 네 가지를 확인합니다.
> 외부와 내부를 나누는 **VPC 3계층 격리**, 정문 API Gateway와 WAF를 통한 **403 경계 차단**, Multi-AZ 기반 **ALB 50:50 트래픽 분산**, 그리고 부하 시 EC2를 최대 6대까지 늘리는 **ASG 자동 확장** 구조를 순서대로 살펴보겠습니다.

<details>
<summary>이 슬라이드 용어 (7개)</summary>

- `VPC` : Virtual Private Cloud, 가상 사설망
- `API GW` : Application Programming Interface Gateway, API 관문
- `WAF` : Web Application Firewall, 웹 방화벽
- `ALB` : Application Load Balancer, 트래픽 분산기
- `Multi-AZ` : Multi-Availability Zone, 다중 가용영역
- `ASG` : Auto Scaling Group, 자동 확장 그룹
- `EC2` : Elastic Compute Cloud, 가상 웹 서버

</details>

#### `p.8` 4. VPC 네트워크 격리 : Public · Private App · Isolated DB 3계층 (30초)
**핵심 키워드**: `Public(ALB)` · `Private App(EC2 + NAT 아웃바운드 게이트웨이)` · `Isolated DB(RDS 3306)` · `Gateway Endpoint`

> VPC 내부는 3계층으로 분리했습니다.
> 외부 인터넷과 닿는 자원은 Public Subnet의 ALB뿐이고, EC2는 사설 망에서 NAT를 통해서만 외부 통신을 합니다.
> RDS MySQL은 **인터넷 경로가 없는 Isolated Subnet(격리 망)**에 두어 EC2 보안 그룹의 `3306` 포트만 허용했고, S3·DynamoDB는 무료 **Gateway Endpoint(전용 연결점)**로 직결해 속도와 비용 효율을 높였습니다.

<details>
<summary>이 슬라이드 용어 (7개)</summary>

- `VPC` : Virtual Private Cloud, 가상 사설망
- `DB` : Database, 데이터베이스
- `ALB` : Application Load Balancer, 트래픽 분산기
- `EC2` : Elastic Compute Cloud, 가상 웹 서버
- `NAT` : Network Address Translation, 아웃바운드 게이트웨이
- `RDS` : Relational Database Service, 관계형 데이터베이스
- `S3` : Simple Storage Service, 객체 스토리지

</details>

#### `p.9` 5. 경계 보안 ① : API Gateway 우회 접속 시 ALB 403 차단 (25초)
**핵심 키워드**: `단일 진입점 강제` · `API GW → X-Origin-Verify 주입` · `ALB 리스너 403 응답`

> 모든 트래픽이 정문 API Gateway를 거치도록 단일 진입점을 강제했습니다.
> API Gateway가 Secrets Manager(비밀 관리)의 `X-Origin-Verify` 헤더를 매 요청에 자동 첨부하면, ALB 리스너가 이를 검증해 일치하는 요청만 EC2로 전달하고 직접 접근은 즉시 `403`을 반환합니다.

<details>
<summary>이 슬라이드 용어 (4개)</summary>

- `API Gateway` : Application Programming Interface Gateway, API 관문
- `ALB` : Application Load Balancer, 트래픽 분산기
- `API GW` : Application Programming Interface Gateway, API 관문
- `EC2` : Elastic Compute Cloud, 가상 웹 서버

</details>

#### `p.10` 5. 경계 보안 ② : AWS WAFv2 SQL Injection 공격 차단 (25초)
**핵심 키워드**: `WAFv2` · `SQLi·Common Rule·Rate Limit 1,500` · `/api/submit 역할 분리`

> ALB 앞 **AWS WAFv2**는 SQLi, 공통 웹 취약점 규칙, 분당 1,500회 제한으로 악성 패턴을 입구에서 차단합니다.
> 한편 코드 제출 본문에는 구문상 따옴표나 SQL 키워드가 포함되므로 `/api/submit`은 WAF 검사를 면제하고 백엔드 **SQL 파라미터 바인딩**이 DB 안전을 전담하게 역할을 분리했습니다.

<details>
<summary>이 슬라이드 용어 (7개)</summary>

- `AWS` : Amazon Web Services, 아마존 웹 서비스
- `WAFv2` : Web Application Firewall v2, 웹 방화벽
- `SQL` : Structured Query Language, 데이터베이스 질의어
- `SQLi` : SQL Injection, SQL 삽입 공격
- `ALB` : Application Load Balancer, 트래픽 분산기
- `WAF` : Web Application Firewall, 웹 방화벽
- `DB` : Database, 데이터베이스

</details>

#### `p.11` 6. 트래픽 분산(ALB) : Multi-AZ EC2 2대 50 : 50 균등 처리 (20초)
**핵심 키워드**: `Multi-AZ 1a·1b` · `Target Group 2/2 Healthy` · `고르게 분산`

> 정상 요청은 서로 다른 가용영역(`us-east-1a`, `1b`)의 `Healthy`(정상) EC2 2대로 고르게 분산됩니다.
> 사이트의 20회 분산 테스트를 실행했을 때도 `1a` 10회, `1b` 10회로 고르게 분산 처리되는 것을 확인할 수 있습니다.

<details>
<summary>이 슬라이드 용어 (3개)</summary>

- `ALB` : Application Load Balancer, 트래픽 분산기
- `Multi-AZ` : Multi-Availability Zone, 다중 가용영역
- `EC2` : Elastic Compute Cloud, 가상 웹 서버

</details>

#### `p.12` 7. 탄력성(Auto Scaling) : 부하 시 EC2 2대 → 최대 6대 자동 증설 (25초)
**핵심 키워드**: `ASG Min 2 / Max 6` · `CPU 40% 또는 응답 1.5초 시 +2대` · `6 × 풀8 = 48 < DB 66`

> CPU 40% 초과나 응답 1.5초 지연 시 ASG가 2대씩 최대 6대까지 EC2를 자동 증설합니다.
> 소형 RDS의 최대 66연결을 지키도록 EC2당 DB 풀을 8개로 산정해, **최대 6대가 가동돼도 `48 < 66`으로 여유 연결 18개를 항상 보존**합니다.

<details>
<summary>이 슬라이드 용어 (5개)</summary>

- `EC2` : Elastic Compute Cloud, 가상 웹 서버
- `DB` : Database, 데이터베이스
- `CPU` : Central Processing Unit, 중앙처리장치
- `ASG` : Auto Scaling Group, 자동 확장 그룹
- `RDS` : Relational Database Service, 관계형 데이터베이스

</details>

#### `p.13` ▶ [영상 ②] 실증 시연 ② : WAF SQLi 403 · ALB 분산 · Target Group & ASG (30초)
> 재생 파일: [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) *(28.6s)*

> **[0~11초 WAF Web ACL & Sampled Requests]** AWS WAFv2 관리형 규칙(`SQLiRuleSet`, `CommonRuleSet`)이 적용돼 있고, URL에 SQL Injection(`?id=0' OR '1'='1`) 공격을 보내면 **Sampled Requests에 즉시 `BLOCK` 차단**이 기록됩니다.
> **[11~17초 ALB 분산 실증]** 사이트에서 `ALB 분산 테스트 20회`를 실행하면 `us-east-1a`(10회)와 `1b`(10회)로 요청이 고르게 분산되는 것을 확인할 수 있습니다.
> **[17~29초 Target Group & ASG]** EC2 Target Group 콘솔의 **`2/2 Healthy` 정상 상태**와 ASG의 `Min 2 → Max 6`(응답지연·CPU 이중 확장 정책)까지 실제 콘솔로 검증됩니다.

<details>
<summary>이 슬라이드 용어 (10개)</summary>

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

</details>

### STEP 03 · 비동기 큐 · 격리 Lambda · DynamoDB (`06:18` ~ `09:05`)

#### `p.14` STEP 03 위치 확인 : 비동기 큐 · 격리 Lambda · DynamoDB (20초)
**핵심 키워드**: `언어별 SQS` · `Lambda 4+4+2 격벽` · `Non-VPC → DynamoDB 직접 기록`

> 세 번째 흐름은 코드 제출 직후 뒷단에서 채점을 처리하는 **비동기 큐와 서버리스 채점 파이프라인**입니다.
> 웹 서버가 채점 완료까지 기다리지 않고 언어별 SQS 큐에 작업만 넘기면, `4+4+2` 격벽으로 격리된 Lambda가 채점을 수행하고 Non-VPC 환경에서 DynamoDB에 결과를 직접 기록합니다.
> 다음 장부터 큐 분리와 실제 연동 코드, 그리고 멀티 언어 채점 결과를 차례로 보겠습니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `SQS` : Simple Queue Service, 비동기 메시지 큐
- `Non-VPC` : Non-Virtual Private Cloud, 가상 사설망 외부

</details>

#### `p.15` 8. 비동기 큐(SQS) 분리 & Lambda 4+4+2 동시성 격리(Bulkhead) (40초)
**핵심 키워드**: `Lambda 전체 한도 10` · `Python 4 + JS 4 + 예비 2` · `Bulkhead(격벽) 격리`

> 현재 계정의 Lambda 전체 동시 실행 한도는 최대 `10`개입니다.
> 이를 **`4 + 4 + 2`로 실행 한도를 나눠 자원을 분리**했습니다.
> Python 채점 큐에 최대 `4`개, Node.js 채점 큐에 최대 `4`개만 배정해 한쪽 언어 채점이 폭주해도 서로의 자원을 뺏지 못하게 했고, 나머지 `2`개는 채점 큐에 할당하지 않고 비워둬서 사용자가 바로 눌러보는 **실시간 `Run(코드 실행)`과 보안 `SOAR(자동 차단)`**이 언제든 즉시 응답하도록 보장했습니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `SQS` : Simple Queue Service, 비동기 메시지 큐
- `SOAR` : Security Orchestration, Automation and Response, 보안 자동 대응

</details>

#### `p.16` 9. [실제 코드 ↔ 결과] EC2 → SQS 큐 전송 & Lambda → DynamoDB 직접 기록 (35초)
**핵심 키워드**: `store.py send_message` · `Lambda → DynamoDB ConditionExpression(조건부 쓰기)` · `멱등성 보장`

> 실제 연동 코드입니다.
> 왼쪽 `store.py`에서 EC2는 채점이 끝날 때까지 기다리지 않고, `send_message`로 언어별 SQS 큐에 작업 JSON만 넣은 뒤 바로 `PENDING(대기)` 응답을 돌려줍니다.
> 덕분에 웹 서버가 채점 부하에 묶이지 않습니다.
> 오른쪽 Non-VPC Lambda는 채점을 마치면 EC2를 다시 거치지 않고 **DynamoDB `update_item`으로 결과를 직접 기록**합니다.
> 이때 `ConditionExpression`으로 상태가 `PENDING`일 때만 갱신하도록 조건을 걸어, SQS 특성상 같은 메시지가 중복 전달되더라도 **결과가 덮어써지지 않고 정확히 1회만 반영되는 멱등성을 보장**합니다.

<details>
<summary>이 슬라이드 용어 (4개)</summary>

- `EC2` : Elastic Compute Cloud, 가상 웹 서버
- `SQS` : Simple Queue Service, 비동기 메시지 큐
- `JSON` : JavaScript Object Notation, 데이터 교환 형식
- `Non-VPC` : Non-Virtual Private Cloud, 가상 사설망 외부

</details>

#### `p.17` 9. Python & Node.js 실시간 채점 실증 & 성공률 100% (25초)
**핵심 키워드**: `Python 3.11 · Node.js 20` · `CW(CloudWatch) Error 0 · 성공률 100%`

> 실제 운영 환경에서 **Python 3.11과 Node.js 20** 두 런타임을 나란히 검증한 결과입니다.
> 언어별로 전용 Non-VPC Lambda를 분리해 두었기 때문에, 서로 다른 런타임 환경이나 라이브러리 충돌 없이 각자 독립적으로 채점을 수행합니다.
> CloudWatch 지표에서도 두 런타임 모두 **에러 `0`건, 성공률 `100%`**를 기록하며 안정적으로 동작하는 것을 확인했습니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `CW` : CloudWatch, 통합 관제
- `Non-VPC` : Non-Virtual Private Cloud, 가상 사설망 외부

</details>

#### `p.18` 10. 실제 AWS 배포 중 발견해 고친 Node.js Lambda 버그 (25초 · *단축 시 15초*)
**핵심 키워드**: `Lambda callback 인자 충돌` · `안전장치(타입 가드) + DLQ 재처리`

> 실제 AWS에 배포해 검증하던 중 Node.js 채점 Lambda에서 오류가 하나 발생했습니다.
> AWS Lambda가 함수를 부를 때 3번째 인자로 `callback` 함수를 자동으로 넘겨주는데, 기존 코드가 이를 다른 값으로 받아들이면서 충돌이 난 것이었습니다.
> 3번째 인자가 함수인지 먼저 확인하는 **안전장치(타입 가드)**를 추가해 해결했고, 이때 실패해서 격리 큐(`DLQ`)에 빠져 있던 작업들도 **다시 정상 큐로 재투입(Redrive)해 유실 없이 모두 복구**되는 것까지 확인했습니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `AWS` : Amazon Web Services, 아마존 웹 서비스
- `DLQ` : Dead-Letter Queue, 실패 격리 큐

</details>

#### `p.19` ▶ [영상 ③] 실증 시연 ③ : Lambda 함수 분리 · 멀티 언어 채점 & DynamoDB (30초)
> 재생 파일: [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) *(28.3s)*

> **[0~4초 Lambda 콘솔]** AWS Lambda 콘솔에서 `online-judge-judge`(Python 3.11)와 `online-judge-judge-js`(Node.js 20.x)가 각각 독립 함수로 배포된 화면입니다.
> **[4~18초 웹 멀티 언어 채점]** 웹에서 Python과 JavaScript 정답 코드를 연달아 제출하면 큐를 거쳐 각각 `67ms`, `235ms` 만에 `ACCEPTED`(정답)로 채점됩니다.
> **[18~28초 DynamoDB]** 방금 채점된 두 건(빨간 박스 강조)이 **DynamoDB `Explore items`** 테이블에 `language`, `status=ACCEPTED`, `rds_synced` 플래그까지 즉시 기록된 모습입니다.

<details>
<summary>이 슬라이드 용어 (1개)</summary>

- `SQS` : Simple Queue Service, 비동기 메시지 큐

</details>

### STEP 04 · 장애 복원 · 보안 자동화 · 관측 & 알림 (`09:05` ~ `13:00`)

#### `p.20` STEP 04 위치 확인 : 장애 복원 · 보안 자동화 · 관측/알림 (20초)
**핵심 키워드**: `DLQ & RDS 연속 채점 복원` · `3중 샌드박스 · SOAR` · `CW → SNS → Gmail`

> 마지막 STEP 04는 **장애 복원, 보안 자동화, 그리고 실시간 관측·알림 구조**입니다.
> 먼저 DLQ 격리와 RDS 장애 중에도 멈추지 않는 연속 채점·자동 동기화를 보고, 이어서 3중 샌드박스와 SOAR 자동 차단, 마지막으로 CloudWatch에서 SNS를 거쳐 운영자 이메일로 이어지는 실시간 경보 흐름을 차례로 확인하겠습니다.

<details>
<summary>이 슬라이드 용어 (5개)</summary>

- `DLQ` : Dead-Letter Queue, 실패 격리 큐
- `RDS` : Relational Database Service, 관계형 데이터베이스
- `SOAR` : Security Orchestration, Automation and Response, 보안 자동 대응
- `CW` : CloudWatch, 통합 관제
- `SNS` : Simple Notification Service, 실시간 알림 서비스

</details>

#### `p.21` 11. 장애 복원 ① : 실패 작업 격리(DLQ) & Redrive(재투입 복구) (35초)
**핵심 키워드**: `SQS 최대 2회 재시도(maxReceiveCount=2)` · `DLQ 격리` · `Redrive(재투입) 100% 복구`

> Lambda가 SQS에서 채점 작업을 꺼내 처리하다가 에러가 나면, SQS는 최대 `2`번까지 자동으로 재시도합니다.
> 만약 **2회 연속 실패**하면, 같은 문제 작업이 큐 앞을 막아 다른 정상 채점까지 지연시키는 것을 방지하기 위해 즉시 **DLQ(실패 격리 큐)**로 빼돌립니다.
> 이후 원인을 해결하고 콘솔이나 관리자 화면에서 `Redrive`(재투입)를 실행하면 격리돼 있던 작업이 본 큐로 돌아가 유실 없이 정상 `ACCEPTED`로 복구됩니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `SQS` : Simple Queue Service, 비동기 메시지 큐
- `DLQ` : Dead-Letter Queue, 실패 격리 큐

</details>

#### `p.22` 12. 장애 복원 ② : RDS 장애 시 Degraded Mode(임시 우회) 무중단 채점 (40초)
**핵심 키워드**: `Circuit Breaker(회로 차단기) 25s` · `TTLCache + DynamoDB 연속 채점` · `rds_synced 자동 동기화`

> 핵심 안정성 장치인 **RDS 무중단 연속 채점 모드**입니다.
> DB 점검이나 일시 단절이 감지되면 **Circuit Breaker(회로 차단기)**가 25초간 작동해 대기 지연을 막고, 즉시 **TTLCache(만료 캐시)와 DynamoDB 기반 Degraded Mode(연속 동작 모드)**로 전환됩니다.
> 덕분에 **DB 점검 중에도 문제 조회와 채점이 중단 없이 통과**하며, 복구 시 백그라운드 워커가 미반영(`rds_synced=false`) 이력을 자동 동기화합니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `RDS` : Relational Database Service, 관계형 데이터베이스
- `DB` : Database, 데이터베이스

</details>

#### `p.23` 13. 3중 보안 샌드박스 & SOAR(보안 위반 자동 차단) (35초)
**핵심 키워드**: `1차 AST · 2차 rlimit · 3차 격리` · `3회 누적 → EventBridge → SOAR` · `60초 403`

> 보안은 예방부터 자동 차단까지 폐루프로 연결했습니다.
> Lambda 내부에서 **1차 AST 구문 분석**, **2차 OS 리소스 제한**(CPU·메모리 256MB·파일 1MB), **3차 독립 서브프로세스**로 실행합니다.
> 여기에 `SECURITY_BLOCKED`(보안 차단)가 3회 누적되면 EventBridge가 **SOAR Lambda**를 실행해 4번째 요청부터 60초간 `403` 차단으로 계정을 보호합니다.

<details>
<summary>이 슬라이드 용어 (4개)</summary>

- `SOAR` : Security Orchestration, Automation and Response, 보안 자동 대응
- `AST` : Abstract Syntax Tree, 추상 구문 트리
- `OS` : Operating System, 운영체제
- `CPU` : Central Processing Unit, 중앙처리장치

</details>

#### `p.24` 14. 운영 기능 : 공유 Rate Limit(429) & 출제 자동 검증 (15초 · *단축 시 10초*)
**핵심 키워드**: `공유 Rate Limit(429, 요청 한도 초과)` · `Workflow Lambda 출제 자동 검증`

> 다중 EC2 환경에서도 **DynamoDB 공유 카운터**로 분당 20회 요청 한도(`429`)를 일관되게 적용하고, 신규 문제는 Workflow Lambda 검증을 통과해야만 `PUBLISHED`(공개)로 전환됩니다.

<details>
<summary>이 슬라이드 용어 (1개)</summary>

- `EC2` : Elastic Compute Cloud, 가상 웹 서버

</details>

#### `p.25` 15. 관측성 ① : CloudWatch 통합 대시보드 & Logs Insights 실시간 분석 (15초)
**핵심 키워드**: `CW` · `Logs Insights 실시간 분석`

> EC2 CPU부터 Lambda 호출·정답·시간초과·보안차단 지표까지 **CloudWatch(통합 관제) 단일 대시보드**에 모았고, `Logs Insights`로 언어별 판정 분포를 즉시 분석합니다.

<details>
<summary>이 슬라이드 용어 (3개)</summary>

- `CW` : CloudWatch, 통합 관제
- `EC2` : Elastic Compute Cloud, 가상 웹 서버
- `CPU` : Central Processing Unit, 중앙처리장치

</details>

#### `p.26` 15. 관측성 ② : 보안 위반 1건 발생 → CloudWatch 경보 → SNS Gmail 수신 (20초)
**핵심 키워드**: `MetricFilter >= 1` · `OK → ALARM` · `SNS(실시간 알림) → Gmail 수신`

> 보안 차단 로그가 단 1건만 기록돼도 CloudWatch Alarm이 `ALARM` 상태로 전환되어, **SNS를 통해 관리자 메일로 즉시 경보 메일**이 발송됩니다.

<details>
<summary>이 슬라이드 용어 (1개)</summary>

- `SNS` : Simple Notification Service, 실시간 알림 서비스

</details>

#### `p.27` 16. IaC · 비밀키 분리 · 운영 최적화 (35초)
**핵심 키워드**: `CFN 2-스택 + SSM 비밀키 분리` · `S3 수명주기 · 단일 NAT` · `백 데이터 · 권한 분리 · 34/34 통과`

> 마지막으로 인프라와 운영 최적화입니다.
> 먼저 **17개 AWS 서비스 전체를 CloudFormation 2-스택(IaC)**으로 코드화해 언제든 동일 환경으로 재배포할 수 있게 했고, DB 비밀번호나 API 키 같은 민감 정보는 코드에 넣지 않고 **SSM Parameter Store로 분리**했습니다.
> 또한 **S3 감사 로그 30일·임시 파일 1일 자동 삭제 수명주기**와 **개발 환경 단일 NAT** 구성으로 불필요한 과금을 줄였습니다.
> 기능 면에서도 `seed_demo_data.py` 백 데이터 사전 적재, `is_admin` 관리자 권한 분리, 그리고 **단위 테스트 34/34 통과**까지 모두 검증을 마쳤습니다.
> 이제 마지막 STEP 04 실증 영상을 보시겠습니다.

<details>
<summary>이 슬라이드 용어 (5개)</summary>

- `IaC` : Infrastructure as Code, 코드형 인프라
- `CFN` : CloudFormation, 인프라 자동화 템플릿
- `SSM` : Systems Manager Parameter Store, 비밀키·설정 저장소
- `S3` : Simple Storage Service, 객체 스토리지
- `NAT` : Network Address Translation, 아웃바운드 게이트웨이

</details>

#### `p.28` ▶ [영상 ④] 실증 시연 ④ : 대회/표절 · RDS 25초 장애 복구 · SOAR · CloudWatch & Gmail (41초)
> 재생 파일: [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) *(40.6s)*

> **[0~9초 ICPC & 표절 100% 탐지]** 사전 적재된 **실시간 ICPC 스코어보드**에 이어, 변수명이나 주석을 바꿔도 코드 구조(AST)가 같으면 **`P1` 표절 의심 3쌍(100%)으로 즉시 탐지**하는 화면입니다.
> **[9~17초 RDS 25초 장애 연속 채점]** 다음으로 **RDS 장애 시뮬레이션을 실행하면 `ONLINE` 상태가 `DEGRADED(Circuit OPEN 25s)`로 전환**되지만, 문제 열람과 채점은 중단 없이 계속 진행됩니다.
> **[17~31초 보안 차단 & CloudWatch 경보]** `os.system` 위험 코드를 제출해 `SECURITY_BLOCKED`로 차단되면 **CloudWatch 대시보드에 집계되고 경보가 즉시 `경보 상태(ALARM)`로 전환**됩니다.
> **[31~41초 Gmail 수신함 & 상세]** 마지막으로 개인 메일을 가린 **실제 Gmail 수신함 최상단에 `ALARM` 및 `SOAR` 차단 알림 메일이 도착**해 있고, 본문에서 `OK -> ALARM` 상태 전환까지 확인하실 수 있습니다.

<details>
<summary>이 슬라이드 용어 (4개)</summary>

- `RDS` : Relational Database Service, 관계형 데이터베이스
- `SOAR` : Security Orchestration, Automation and Response, 보안 자동 대응
- `ICPC` : International Collegiate Programming Contest, 국제 대학생 프로그래밍 경시대회
- `CW` : CloudWatch, 통합 관제

</details>

### 마무리 & Q&A (`12:43` ~ `13:00`+)

#### `p.29` Thank you! (15초)
> 정리하면 이 프로젝트는 코드 채점 기능 위에 **경계 보안·다중 분산·비동기 격리·무중단 장애 복원·자동 관제 알림**까지 전 과정을 CloudFormation(코드형 인프라)으로 완성한 AWS 클라우드 아키텍처입니다.
> 경청해 주셔서 감사합니다.
> 질문 받겠습니다.

<details>
<summary>이 슬라이드 용어 (1개)</summary>

- `AWS` : Amazon Web Services, 아마존 웹 서비스

</details>

---

👉 **Q&A 예상 질문 40선**: [PRESENTATION_QNA_40.md](file:///Users/hun/Online_Code_Judge/docs/PRESENTATION_QNA_40.md) · **인터랙티브 프롬프터**: [발표자_대본.html](file:///Users/hun/Online_Code_Judge/docs/%EB%B0%9C%ED%91%9C%EC%9E%90_%EB%8C%80%EB%B3%B8.html)

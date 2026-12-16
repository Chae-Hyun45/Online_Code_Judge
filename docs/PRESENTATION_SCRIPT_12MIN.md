# Online Code Judge 10분 실전 발표 대본 (`발표+영상 7분` + `질문·실시간 시연 3분`)

> **발표자 전용 화면(모바일 추천)**: [발표자_대본.html](file:///Users/hun/Online_Code_Judge/docs/%EB%B0%9C%ED%91%9C%EC%9E%90_%EB%8C%80%EB%B3%B8.html) · **다이어그램 질문 치트시트**: [다이어그램_질문대비.txt](file:///Users/hun/Online_Code_Judge/docs/%EB%8B%A4%EC%9D%B4%EC%96%B4%EA%B7%B8%EB%9E%A8_%EC%A7%88%EB%AC%B8%EB%8C%80%EB%B9%84.txt) · **Q&A 40선**: [PRESENTATION_QNA_40.md](file:///Users/hun/Online_Code_Judge/docs/PRESENTATION_QNA_40.md)
> **발표 슬라이드**: [Online_Code_Judge_발표용.html](file:///Users/hun/Online_Code_Judge/Online_Code_Judge_발표용.html) (총 `29`장 = 본 슬라이드 25장 + 영상 4장)
> **시간 배분 (총 10분)**: 슬라이드 핵심 설명 **`약 5분`** + 콘솔 영상 4편 **`2분 2초`** = **`7분 2초` 발표 완료** → **질문·실시간 시연 `3분`**

---

## 0. 발표장 단축키 & 10분 페이스

| 단축키 | 동작 |
| :--- | :--- |
| **`F`** | 전체화면 진입 / 해제 |
| **`→`** / **`←`** | 다음 / 이전 슬라이드 (**영상 슬라이드 진입 시 자동 재생**) |
| **`Space`** | 영상: **재생/일시정지** · 일반: **다음 슬라이드** |
| **`R`** | 현재 영상 **처음부터 다시 재생** |

> **페이스 팁**: 각 장은 **10~15초(1~2문장)**만 말하고 바로 넘기세요. 영상 4편은 총 **2분 2초** 고정이므로 말만 짧게 치면 **정확히 7분대**에 끝납니다.

## 1. 7분 발표 + 3분 Q&A·시연 타임라인 (`p.1` ~ `p.29`)

| 구간 | 페이지 | 핵심 내용 & 삽입 영상 | 배정 시간 | 누적 |
| :--- | :---: | :--- | :---: | :---: |
| **도입** | `p.1` ~ `p.2` | 주제 소개 + 4단계 흐름 | 0분 20초 | `00:20` |
| **STEP 01** | `p.3` ~ `p.5` | 실행 분리 이유 · 제약 해결 · 전체 설계도 | 1분 00초 | `01:20` |
| **▶ 영상 ①** | **`p.6`** | [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) (**CloudFormation · VPC · Secrets · 웹앱**) | **24초** | **`01:44`** |
| **STEP 02** | `p.7` ~ `p.12` | VPC 3계층 · ALB 403 · 웹 방화벽(WAF) · 다중 가용영역 · 오토 스케일링(ASG) | 1분 15초 | `02:59` |
| **▶ 영상 ②** | **`p.13`** | [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) (**웹 방화벽 403 · ALB 분산 · 대상 그룹 · ASG**) | **29초** | **`03:28`** |
| **STEP 03** | `p.14` ~ `p.18` | SQS `4+4+2` · 연동 코드 · Python/Node.js 100% · 버그 수정 | 1분 00초 | `04:28` |
| **▶ 영상 ③** | **`p.19`** | [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) (**Lambda 분리 · 채점 · DynamoDB**) | **28초** | **`04:56`** |
| **STEP 04** | `p.20` ~ `p.27` | 실패 격리 큐(DLQ) · RDS 무중단 · SOAR · 운영 · CloudWatch/SNS · IaC | 1분 15초 | `06:11` |
| **▶ 영상 ④** | **`p.28`** | [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) (**대회/표절 · RDS 25초 복구 · SOAR · Gmail**) | **41초** | **`06:52`** |
| **마무리** | `p.29` | 핵심 요약 + 질의응답·실시간 시연 시작 | 0분 10초 | **`07:02`** |
| **Q&A + 시연** | (질의응답) | 다이어그램 질문 답변 + 핵심 4동작 라이브 시연 | **~3분** | **`10:00`** |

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

### 도입 (`00:00` ~ `00:20`)

#### `p.1` 표지 (8초)
**핵심 키워드**: `코드 실행 계층 격리` · `AWS 17개 서비스 4계층`

> 안녕하세요, AWS 격리 샌드박스 기반 온라인 코드 채점 시스템을 발표할 김채현입니다.
> 제출 코드를 어떻게 격리하고 무중단으로 설계했는지 AWS 구조와 콘솔 영상으로 빠르게 설명드리겠습니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `AWS` : Amazon Web Services, 아마존 웹 서비스
- `DB` : Database, 데이터베이스

</details>

#### `p.2` 목차 : 오늘 살펴볼 4가지 흐름 (12초)
**핵심 키워드**: `STEP 1 서비스 소개와 전체 설계도` · `STEP 2 경계 보안과 다중 서버 분산` · `STEP 3 채점 분리` · `STEP 4 장애 복원·보안 자동화·관측`

> 발표는 **STEP 1 서비스 소개와 전체 설계도**, **STEP 2 경계 보안과 다중 서버 분산**, **STEP 3 채점 분리**, **STEP 4 장애 복원·보안 자동화·관측** 순으로 진행하고 각 단계 끝마다 실제 콘솔 영상으로 확인하겠습니다.

---

### STEP 01 · 서비스 소개와 전체 설계도 (`00:20` ~ `01:44`)

#### `p.3` 1. 왜 '실행 환경'을 웹 서버(EC2)에서 분리했나? (20초)
**핵심 키워드**: `웹 서버 직접 실행 위험 3가지` · `EC2 접수(202)` · `비동기 메시지 큐(SQS) + VPC 밖 Lambda`

> 먼저 **STEP 1 서비스 소개와 설계 배경**입니다.
> EC2 웹 서버에서 사용자 코드를 직접 실행하면 호스트 장악, 환경변수 암호 탈취, 무한루프로 인한 서버 마비 위험이 큽니다.
> 그래서 EC2는 `202` 접수만 담당하고, 실제 실행은 **비동기 메시지 큐(SQS) 뒤 VPC 밖 1회용 Lambda**가 맡도록 분리했습니다.

<details>
<summary>이 슬라이드 용어 (3개)</summary>

- `EC2` : Elastic Compute Cloud, 가상 웹 서버
- `SQS` : Simple Queue Service, 비동기 메시지 큐
- `VPC` : Virtual Private Cloud, 가상 사설망

</details>

#### `p.4` 2. 실습실 계정(Learner Lab)의 제약을 AWS 조합으로 해결 (20초)
**핵심 키워드**: `LabRole` · `API Gateway + 웹 방화벽(WAF)` · `SSM Session Manager` · `Lambda 4+4+2`

> 다음은 Learner Lab 계정 제약을 해결한 설계입니다.
> CloudFront 대신 **API Gateway와 웹 방화벽(WAF)**으로 HTTPS와 앞단 보안을 구현했고, `LabRole` 단일 재사용과 **SSM Session Manager**(SSH 22 제거)로 보안성을 높였습니다.
> 또 Lambda 한도 10개는 `4+4+2` 분리, RDS 연결은 EC2당 8개 풀로 제한했습니다.

<details>
<summary>이 슬라이드 용어 (5개)</summary>

- `IAM` : Identity and Access Management, 접근 권한 관리
- `WAF` : Web Application Firewall, 웹 방화벽
- `RDS` : Relational Database Service, 관계형 데이터베이스
- `EC2` : Elastic Compute Cloud, 가상 웹 서버
- `SSM` : Systems Manager, 웹 터미널·설정 관리 서비스

</details>

#### `p.5` 3. 전체 AWS 아키텍처 한눈에 보기 (20초)
**핵심 키워드**: `위 가운데(API GW·WAF·ALB)` → `가운데 VPC(EC2·RDS)` → `왼쪽(SQS·Lambda·SOAR)` → `오른쪽(DynamoDB·S3·관제)`

> 다음은 전체 AWS 설계도입니다.
> **[맨 위 가운데]**에서 사용자 요청이 API Gateway와 **웹 방화벽(WAF)**을 통과해 **ALB 로드밸런서**로 들어오고, **[가운데 보라색 VPC]**의 다중 가용영역 EC2 2대와 격리된 RDS로 전달됩니다.
> **[왼쪽 VPC 밖]**에서는 EC2가 보낸 작업을 **비동기 메시지 큐(SQS)**와 Python·Node.js Lambda가 채점하고, 위반 시 EventBridge와 **SOAR 보안 자동 대응**이 자동 차단합니다.
> **[오른쪽]**에서는 VPC 엔드포인트를 통해 **DynamoDB·S3**에 결과를 저장하고, **[오른쪽 아래에서 위 관리자 쪽]**으로 **CloudWatch와 SNS**가 경보 메일을 보냅니다.

<details>
<summary>이 슬라이드 용어 (6개)</summary>

- `WAF` : Web Application Firewall, 웹 방화벽
- `ALB` : Application Load Balancer, 트래픽 분산기
- `VPC` : Virtual Private Cloud, 가상 사설망
- `SQS` : Simple Queue Service, 비동기 메시지 큐
- `SOAR` : Security Orchestration, Automation and Response, 보안 자동 대응
- `SNS` : Simple Notification Service, 실시간 알림 서비스

</details>

#### `p.6` ▶ [영상 ①] 실증 시연 ① : CloudFormation · VPC 3계층 · Secrets Manager & 웹 앱 (24초)
> 재생 파일: [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) *(24.0s · 진입 시 자동 재생)*

- **보이스오버**:
  - *(0~6초 CloudFormation)* "실제 AWS 콘솔입니다. 네트워크와 플랫폼 전체가 CloudFormation으로 자동 배포된 상태입니다."
  - *(6~13초 VPC 리소스 맵)* "VPC 리소스 맵에서 2개 가용영역의 6개 서브넷과 NAT 게이트웨이, S3·DynamoDB 엔드포인트를 볼 수 있습니다."
  - *(13~18초 Secrets Manager)* "DB 암호와 인증 키는 Secrets Manager에 코드 밖으로 분리 보관했습니다."
  - *(18~24초 실배포 웹 앱)* "실배포 웹 사이트도 사전 백 데이터와 함께 바로 동작합니다."

---

### STEP 02 · 경계 보안과 다중 서버 분산 (`01:44` ~ `03:28`)

#### `p.7` STEP 02 위치 확인 : 경계 보안 & 다중 서버 (10초)
**핵심 키워드**: `VPC 3계층` · `웹 방화벽(WAF) & ALB 403` · `다중 가용영역 분산` · `오토 스케일링(ASG)`

> 다음은 **STEP 2 경계 보안과 다중 서버 분산**입니다.
> 빨간 박스로 표시된 **① 진입부(API Gateway·웹 방화벽(WAF)·ALB 로드밸런서)**와 **② 내부 VPC 3계층·EC2 오토 스케일링(ASG)** 구간을 차례로 보겠습니다.

#### `p.8` 4. VPC 네트워크 격리 : Public · Private App · Isolated DB 3계층 (15초)
**핵심 키워드**: `Public(ALB·NAT)` · `Private(EC2)` · `Isolated(RDS 3306)` · `Gateway Endpoint`

> 다음은 **네트워크 격리 구조**입니다.
> 외부 인터넷에 닿는 자원은 Public의 **ALB 로드밸런서**와 **NAT 게이트웨이**뿐이며, Private EC2는 외부 직접 접속이 차단되고, RDS는 인터넷 경로가 없는 격리 망에서 `3306` 포트만 허용됩니다.
> 또 S3·DynamoDB 통신은 무료 **Gateway Endpoint**로 직결해 속도와 비용 효율을 높였습니다.

#### `p.9` 5. 경계 보안 ① : API Gateway 우회 접속 시 ALB 403 차단 (12초)
**핵심 키워드**: `단일 진입점` · `X-Origin-Verify` · `ALB 403 차단`

> 다음은 **우회 접속 차단**입니다.
> API Gateway가 `X-Origin-Verify` 비밀 암호 헤더를 주입하면, **ALB 로드밸런서**는 암호가 없으면 즉시 `403`으로 차단하고 암호가 일치할 때만 내부 EC2로 전달합니다.

#### `p.10` 5. 경계 보안 ② : 웹 방화벽(WAF) SQL 삽입 공격 차단 (15초)
**핵심 키워드**: `웹 방화벽(WAF)` · `SQL 삽입 공격(SQLi) 차단` · `/api/submit 예외`

> 다음은 **웹 방화벽(WAF) 방어**입니다.
> 앞단에서 **SQL 삽입 공격(SQLi)**과 분당 1,500회 요청을 차단하되, 학생 코드 오탐 방지를 위해 `/api/submit` 코드 제출만 **웹 방화벽 예외**로 통과시키고 뒷단 백엔드 파라미터 바인딩과 **Lambda 샌드박스**가 안전 검사를 전담합니다.

#### `p.11` 6. 트래픽 분산(ALB) : 다중 가용영역 EC2 2대 고르게 분산 (10초)
**핵심 키워드**: `다중 가용영역(1a·1b)` · `고르게 분산`

> 다음은 **트래픽 분산 부분**입니다.
> 정상 요청은 두 가용영역(`1a`, `1b`)의 EC2 2대로 고르게 나뉘며, 사이트 20회 분산 테스트로 바로 확인할 수 있습니다.

#### `p.12` 7. 탄력성(Auto Scaling) : 부하 시 EC2 2대 → 최대 6대 자동 증설 (13초)
**핵심 키워드**: `오토 스케일링(ASG) 2→6대` · `CPU 40% / 지연 1.5초` · `DB 연결 보호`

> 다음은 **자동 확장, 탄력성 부분**입니다.
> CPU 40% 초과나 1.5초 지연 시 **오토 스케일링(ASG)**이 EC2를 2대에서 최대 6대까지 늘리며, 서버당 DB 풀 8개(`48 < 66`)로 RDS 과부하를 막습니다.

#### `p.13` ▶ [영상 ②] 실증 시연 ② : 웹 방화벽(WAF) 403 · ALB 분산 · 대상 그룹 & ASG (29초)
> 재생 파일: [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) *(28.6s)*

- **보이스오버**:
  - *(0~11초 WAF 차단)* "**웹 방화벽(WAF)**에 SQL 삽입 공격 요청을 보내면 즉시 `BLOCK` 기록이 잡힙니다."
  - *(11~17초 ALB 분산)* "분산 테스트 20회 시 `1a`와 `1b` 두 가용영역으로 고르게 분산됩니다."
  - *(17~29초 대상 그룹 & ASG)* "대상 그룹 `2/2 Healthy` 상태와 오토 스케일링(ASG) 2~6대 정책이 확인됩니다."

---

### STEP 03 · 채점 분리 : SQS · Lambda · DB (`03:28` ~ `04:56`)

#### `p.14` STEP 03 위치 확인 : 채점 분리 (SQS · Lambda · DynamoDB) (10초)
**핵심 키워드**: `비동기 메시지 큐(SQS)` · `Lambda 4+4+2` · `DynamoDB 직접 기록`

> 다음은 **STEP 3 채점 분리** 구간입니다.
> 빨간 박스의 **① 언어별 비동기 메시지 큐(SQS) + VPC 밖 1회용 Lambda**와 **② DynamoDB·S3 저장 구간**을 살펴보겠습니다.

#### `p.15` 8. 비동기 큐(SQS) 분리 & Lambda 4+4+2 동시성 자원 분리 (15초)
**핵심 키워드**: `Python 4 + Node.js 4 + 예비 2` · `자원 분리`

> 다음은 **큐와 Lambda 자원 분리**입니다.
> Lambda 동시성 한도 10개를 Python `4`, Node.js `4`, 실시간 테스트·**SOAR 보안 자동 대응** 예비 `2`로 나누어 채점이 폭주해도 즉시 응답합니다.

#### `p.16` 9. [실제 코드 ↔ 결과] EC2 → SQS 큐 전송 & Lambda → DynamoDB 직접 기록 (15초)
**핵심 키워드**: `send_message` · `update_item 조건부 쓰기` · `멱등성`

> 다음은 **실제 연동 코드와 멱등성 보장**입니다.
> EC2는 `send_message` 후 바로 `PENDING`을 반환해 부하를 없애고, Lambda는 DynamoDB `update_item`에 `ConditionExpression`을 걸어 `PENDING` 상태일 때만 1회 갱신합니다.
> 덕분에 SQS 특성상 같은 메시지가 중복 전달돼도 결과가 덮어써지지 않는 **멱등성**을 보장합니다.

#### `p.17` 9. Python & Node.js 실시간 채점 실증 & 성공률 100% (12초)
**핵심 키워드**: `Python · Node.js 100%` · `VPC 밖 배치 이유 2가지`

> 다음은 **Python·Node.js 채점 결과**로 CloudWatch 오류 0건, 성공률 100%입니다.
> Lambda를 **VPC 밖에 둔 이유**는 네트워크 연결(`ENI`) 지연을 없애고 해킹 시 내부 DB망 접근을 막기 위해서입니다.

#### `p.18` 10. 실제 AWS 배포 중 발견해 고친 Node.js Lambda 버그 (8초)
**핵심 키워드**: `callback 충돌 해결` · `실패 격리 큐(DLQ) 복구`

> 다음은 **Node.js 트러블슈팅**입니다.
> Lambda 3번째 `callback` 인자 충돌을 타입 검사로 고치고, **실패 격리 큐(DLQ)** 작업도 재투입으로 모두 복구했습니다.

#### `p.19` ▶ [영상 ③] 실증 시연 ③ : Lambda 함수 분리 · 멀티 언어 채점 & DynamoDB (28초)
> 재생 파일: [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) *(28.3s)*

- **보이스오버**:
  - *(0~4초 Lambda 콘솔)* "Python과 Node.js 채점 Lambda가 독립 함수로 배포된 화면입니다."
  - *(4~18초 웹 채점)* "Python과 JavaScript 정답 제출 시 각각 `67ms`, `235ms` 만에 정답 처리됩니다."
  - *(18~28초 DynamoDB)* "방금 채점된 두 건이 DynamoDB 테이블에 즉시 기록된 모습입니다."

---

### STEP 04 · 장애 복원 · 보안 자동화 · 관측 (`04:56` ~ `07:02`)

#### `p.20` STEP 04 위치 확인 : 장애 복원 · 보안 자동화 · 관측/알림 (8초)
**핵심 키워드**: `실패 격리 큐(DLQ)` · `RDS 무중단` · `SOAR 보안 자동 대응` · `CloudWatch → SNS`

> 마지막 **STEP 4 장애 복원, 보안 자동화, 관측·알림** 구간입니다.
> 빨간 박스로 표시된 **① EventBridge·SOAR 보안 자동 대응**, **② RDS 회로 차단기**, **③ CloudWatch→SNS 이메일 경보** 흐름을 차례로 확인하겠습니다.

#### `p.21` 11. 장애 복원 ① : 실패 작업 격리(DLQ) & Redrive(재투입 복구) (10초)
**핵심 키워드**: `2회 실패 → DLQ` · `Redrive 복구`

> 다음은 **실패 격리와 복구**입니다.
> 채점 중 에러가 나면 SQS가 최대 2회 재시도하고, 2회 연속 실패 시 다른 정상 채점이 밀리지 않도록 즉시 **실패 격리 큐(DLQ)**로 분리합니다.
> 이후 원인을 고치고 관리자 화면에서 재투입(`Redrive`)을 누르면 본 큐로 돌아가 유실 없이 정상 복구됩니다.

#### `p.22` 12. 장애 복원 ② : RDS 장애 시 Degraded Mode(임시 우회) 무중단 채점 (12초)
**핵심 키워드**: `회로 차단기 25초` · `캐시 + DynamoDB 연속 채점` · `자동 동기화`

> 다음은 **RDS 무중단 채점**입니다.
> DB 장애 시 25초 회로 차단기가 열리며 메모리 캐시와 DynamoDB로 채점을 유지하고, 복구 시 미반영 이력을 자동 동기화합니다.

#### `p.23` 13. 3중 보안 샌드박스 & SOAR(보안 자동 대응) (12초)
**핵심 키워드**: `구문 분석(AST)·자원 제한·격리` · `3회 → SOAR 403`

> 다음은 **3중 보안 샌드박스와 자동 대응**입니다.
> Lambda 내부에서 **1차 구문 분석(AST)**으로 `os.system` 같은 위험 문법을 막고, **2차 OS 자원 제한**(메모리 256MB·파일 1MB)과 **3차 독립 서브프로세스**로 격리 실행합니다.
> 여기에 보안 차단이 3회 누적되면 EventBridge가 **SOAR 보안 자동 대응**을 호출해 60초간 계정을 `403` 차단합니다.

#### `p.24` 14. 운영 기능 : 공유 요청 제한(429) · 출제 검증 · 알고리즘 대회(ICPC) (10초)
**핵심 키워드**: `공유 429` · `출제 검증` · `알고리즘 대회(ICPC)`

> 다음은 **운영 기능**입니다.
> 실제 코딩테스트나 **알고리즘 대회(ICPC)**에서는 동시 제출 폭주와 부정행위가 한꺼번에 일어납니다.
> 이를 뒷받침하기 위해 **DynamoDB 공유 `429` 제한**, **새 문제 자동 검증**, 오답 20분 패널티가 반영되는 **실시간 대회 스코어보드**, 그리고 관리자 해제 기능까지 함께 구현했습니다.

#### `p.25` 15. 관측성 ① : CloudWatch 통합 대시보드 & Logs Insights 실시간 분석 (12초)
**핵심 키워드**: `CloudWatch 대시보드` · `Logs Insights 최근 30건 집계`

> 다음은 **통합 관제와 로그 분석**입니다.
> EC2 CPU 사용률부터 Lambda 호출, 정답, 시간초과, 보안 차단 지표까지 **CloudWatch** 단일 대시보드에 모아 한 화면에서 모니터링합니다.
> 또한 `Logs Insights` 쿼리를 통해 로그 파일을 일일이 열지 않고도 Python·Node.js 최근 30건 판정 분포를 1초 만에 집계할 수 있습니다.

#### `p.26` 15. 관측성 ② : 보안 위반 1건 발생 → CloudWatch 경보 → SNS 이메일 수신 (8초)
**핵심 키워드**: `CloudWatch 경보` · `SNS → Gmail`

> 다음은 **실시간 경보**입니다.
> `os.system`이나 `os.environ` 같은 위험 코드 제출로 보안 차단(`SECURITY_BLOCKED`)이 단 1건만 발생해도 CloudWatch 경보(`OK → ALARM`)가 울려 **SNS**로 관리자 메일이 즉시 발송됩니다.

#### `p.27` 16. 코드형 인프라(IaC) · 비밀키 분리 · 운영 최적화 (10초)
**핵심 키워드**: `CloudFormation 104개 리소스` · `Secrets Manager` · `단일 NAT · 34/34`

> 마지막으로 전체 **104개 리소스를 CloudFormation(IaC)**으로 코드화해 명령 한 줄로 언제든 동일 환경을 자동 배포·삭제할 수 있게 했습니다.
> 또 Secrets Manager로 비밀키 유출을 막고 단일 NAT로 비용을 절감했으며, 단위 테스트 `34/34` 통과까지 안정성을 검증했습니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `IaC` : Infrastructure as Code, 코드형 인프라
- `NAT` : Network Address Translation, 아웃바운드 게이트웨이

</details>

#### `p.28` ▶ [영상 ④] 실증 시연 ④ : 대회/표절 · RDS 25초 장애 복구 · SOAR · CloudWatch & Gmail (41초)
> 재생 파일: [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) *(40.6s)*

- **보이스오버**:
  - *(0~9초 대회 & 표절)* "**알고리즘 대회(ICPC)** 스코어보드와 **구문 분석(AST)** 기반 표절 100% 탐지 화면입니다."
  - *(9~17초 RDS 장애)* "RDS 장애 중에도 비상 모드로 채점이 중단 없이 이어집니다."
  - *(17~31초 보안 & 경보)* "`os.system` 차단 시 CloudWatch 대시보드 집계와 `ALARM` 전환이 일어납니다."
  - *(31~41초 Gmail 수신)* "실제 Gmail에 `ALARM`과 **SOAR 보안 자동 대응** 메일이 도착한 모습입니다."

---

### 마무리 (`06:52` ~ `07:02`)

#### `p.29` Thank you! (10초)
> 이상으로 경계 보안, 비동기 격리, 무중단 복원, 자동 관제까지 **코드형 인프라(IaC)**로 구현한 온라인 코드 채점 시스템 발표를 마치겠습니다.
> 질문 받겠습니다.

---

👉 **다이어그램 질문 대비**: [다이어그램_질문대비.txt](file:///Users/hun/Online_Code_Judge/docs/%EB%8B%A4%EC%9D%B4%EC%96%B4%EA%B7%B8%EB%9E%A8_%EC%A7%88%EB%AC%B8%EB%8C%80%EB%B9%84.txt) · **Q&A 40선**: [PRESENTATION_QNA_40.md](file:///Users/hun/Online_Code_Judge/docs/PRESENTATION_QNA_40.md) · **프롬프터**: [발표자_대본.html](file:///Users/hun/Online_Code_Judge/docs/%EB%B0%9C%ED%91%9C%EC%9E%90_%EB%8C%80%EB%B3%B8.html)

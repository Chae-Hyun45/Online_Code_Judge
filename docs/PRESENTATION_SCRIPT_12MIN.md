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

> **시간 조절**: 11분 내 단축 필요 시 `p.18`(Node.js Lambda 버그)과 `p.24`(운영 기능)를 한 문장(10초)으로 줄이고, **STEP 04(실패 격리 큐 · RDS 연속 채점 · SOAR 보안 자동 대응 · SNS)와 영상 ④** 비중을 유지하세요.

## 1. 13분 전체 타임라인 (`p.1` ~ `p.29`)

| 구간 | 페이지 | 핵심 내용 & 삽입 영상 | 배정 시간 | 누적 |
| :--- | :---: | :--- | :---: | :---: |
| **도입** | `p.1` ~ `p.2` | 핵심 설계 목표 + 4단계 흐름 | 0분 45초 | `00:45` |
| **STEP 01** | `p.3` ~ `p.5` | 서비스 소개 · 제약 해결 · 전체 설계도 | 1분 50초 | `02:35` |
| **▶ 영상 ①** | **`p.6`** | [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) (**CloudFormation · VPC · Secrets Manager · 웹앱**) | **24초** | **`02:59`** |
| **STEP 02** | `p.7` ~ `p.12` | VPC 3계층 · ALB 403 · 웹 방화벽(WAF) · 다중 가용영역 분산 · 오토 스케일링(ASG) | 2분 25초 | `05:24` |
| **▶ 영상 ②** | **`p.13`** | [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) (**웹 방화벽(WAF) 403 · ALB 분산 · 대상 그룹 · ASG**) | **29초** | **`05:53`** |
| **STEP 03** | `p.14` ~ `p.18` | 채점 분리(SQS `4+4+2` · DynamoDB · Python/Node.js 100% · 버그 수정) | 1분 55초 | `07:48` |
| **▶ 영상 ③** | **`p.19`** | [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) (**SQS 큐 · Lambda 동시성 4+4 · 채점 · DynamoDB**) | **28초** | **`08:16`** |
| **STEP 04** | `p.20` ~ `p.27` | 실패 격리 큐(DLQ) · RDS 무중단 · SOAR 보안 자동 대응 · 운영 · CloudWatch/SNS · 코드형 인프라(IaC) | 3분 05초 | `11:21` |
| **▶ 영상 ④** | **`p.28`** | [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) (**대회/표절 · RDS 25초 복구 · SOAR · Gmail**) | **41초** | **`12:02`** |
| **마무리** | `p.29` | 핵심 요약 + 질의응답 시작 | 0분 15초 | **`12:17`** |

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
**핵심 키워드**: `코드 실행 계층 격리` · `AWS 17개 서비스 4계층`

> 안녕하세요, AWS 격리 샌드박스 기반 온라인 코드 채점 시스템을 발표할 김채현입니다.
> 오늘은 **제출 코드를 네트워크·서버·실행 계층에서 어떻게 격리하고, 데이터베이스 장애나 보안 위협에도 중단 없이 동작하게 설계했는지** AWS 구조와 콘솔 영상 중심으로 설명드리겠습니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `AWS` : Amazon Web Services, 아마존 웹 서비스
- `DB` : Database, 데이터베이스

</details>

#### `p.2` 목차 : 오늘 살펴볼 4가지 흐름 (20초)
**핵심 키워드**: `STEP 1 서비스 소개와 전체 설계도` · `STEP 2 경계 보안과 다중 서버 분산` · `STEP 3 채점 분리` · `STEP 4 장애 복원·보안 자동화·관측`

> 발표는 사용자가 코드를 제출할 때 AWS 내부에서 일어나는 4단계 순서대로 진행합니다.
> **STEP 1**에서는 서비스 소개와 전체 설계도를, **STEP 2**에서는 경계 보안과 다중 서버 분산 구조를 살펴봅니다.
> 이어서 **STEP 3**에서는 비동기 메시지 큐와 Lambda 기반 채점 분리 구조를, 마지막 **STEP 4**에서는 장애 복원, 보안 자동화, 관측·알림 흐름을 보고 각 단계 끝마다 실제 AWS 관리 콘솔 영상으로 확인하겠습니다.

---

### STEP 01 · 서비스 소개와 전체 설계도 (`00:45` ~ `02:59`)

#### `p.3` 1. 왜 '실행 환경'을 웹 서버(EC2)에서 분리했나? (35초)
**핵심 키워드**: `웹 서버 직접 실행 위험 3가지` · `EC2 접수(202)` · `비동기 메시지 큐(SQS) + 가상 사설망(VPC) 밖 Lambda`

> 먼저 **STEP 1 서비스 소개와 설계 배경**입니다.
> 온라인 코드 채점 사이트에서 사용자 코드를 EC2 웹 서버 안에서 직접 실행하면 세 가지 큰 문제가 생깁니다.
> 첫째 `os.system` 호출로 **호스트 서버를 장악**할 수 있고, 둘째 환경변수의 **데이터베이스 암호나 비밀키가 탈취**될 수 있으며, 셋째 무한 루프 동시 요청 시 서버 자원이 고갈돼 **전체 API 서버가 마비**됩니다.
> 그래서 EC2는 요청을 받아 `202` 응답으로 접수만 담당하고, 실제 코드 실행은 **비동기 메시지 큐(SQS) 뒤의 가상 사설망(VPC) 밖 1회용 Lambda**가 격리 실행 후 폐기하도록 분리했습니다.

<details>
<summary>이 슬라이드 용어 (3개)</summary>

- `EC2` : Elastic Compute Cloud, 가상 웹 서버
- `SQS` : Simple Queue Service, 비동기 메시지 큐
- `VPC` : Virtual Private Cloud, 가상 사설망

</details>

#### `p.4` 2. 실습실 계정(Learner Lab)의 제약을 AWS 조합으로 해결 (30초)
**핵심 키워드**: `LabRole 단일 재사용` · `API Gateway + 웹 방화벽(WAF)` · `Lambda 4+4+2` · `SSM Session Manager`

> 다음은 교육용 AWS Academy Learner Lab 계정의 제약을 해결한 설계 조합입니다.
> CloudFront 대신 **API Gateway와 웹 방화벽(WAF)** 조합으로 암호화 통신(HTTPS)과 앞단 보안을 구현했고, 새 권한 생성 제약은 기존 `LabRole` 단일 재사용으로 해결했습니다.
> 또 SSH 22번 포트를 여는 대신 **SSM Session Manager**로 안전하게 접속하도록 구성했고, Lambda 동시성 한도 10개는 **`4+4+2` 자원 분리**로, 소형 RDS 연결 한도는 **EC2당 8개 풀 제한**으로 안정성을 확보했습니다.

<details>
<summary>이 슬라이드 용어 (5개)</summary>

- `IAM` : Identity and Access Management, 접근 권한 관리
- `WAF` : Web Application Firewall, 웹 방화벽
- `RDS` : Relational Database Service, 관계형 데이터베이스
- `EC2` : Elastic Compute Cloud, 가상 웹 서버
- `SSM` : Systems Manager, 웹 터미널·설정 관리 서비스

</details>

#### `p.5` 3. 전체 AWS 아키텍처 한눈에 보기 (35초)
**핵심 키워드**: `위 가운데(API GW·WAF·ALB)` → `가운데 보라색 VPC(EC2·RDS)` → `왼쪽(SQS·Lambda·SOAR)` → `오른쪽(DynamoDB·S3·관제)`

> 다음은 전체 AWS 아키텍처 설계도입니다.
> **[맨 위 가운데]**에서 사용자 요청이 API Gateway와 **웹 방화벽(WAF)**을 거쳐 **ALB 로드밸런서**로 들어오고, **[가운데 보라색 가상 사설망(VPC)]** 내부 다중 가용영역의 EC2 2대와 격리된 RDS로 전달됩니다.
> **[왼쪽 VPC 밖]**에서는 EC2가 보낸 작업을 **비동기 메시지 큐(SQS)**와 Python·Node.js Lambda가 받아 채점하고, 위반 발생 시 EventBridge와 **SOAR 보안 자동 대응**이 동작합니다.
> **[오른쪽]**에서는 VPC 엔드포인트를 통해 **DynamoDB와 S3**에 결과를 저장하고, **[오른쪽 아래에서 위 관리자 쪽]**으로 **CloudWatch와 SNS**가 이메일 경보를 발송합니다.
> 실제 배포된 콘솔 화면을 영상으로 보시겠습니다.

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
  - *(0~6초 CloudFormation)* "실제 AWS 관리 콘솔입니다. 네트워크와 플랫폼 전체가 CloudFormation으로 일괄 자동 배포된 상태입니다."
  - *(6~13초 VPC 리소스 맵)* "가상 사설망(VPC) 리소스 맵을 보면 2개 가용영역의 6개 서브넷과 NAT 게이트웨이, S3·DynamoDB 엔드포인트 연결을 확인할 수 있습니다."
  - *(13~18초 Secrets Manager)* "데이터베이스 암호와 인증 키, 검증 토큰은 Secrets Manager에 안전하게 분리 보관했습니다."
  - *(18~24초 실배포 웹 앱)* "배포된 웹 사이트에서도 사전 적재된 문제와 제출 이력이 정상 동작합니다."

---

### STEP 02 · 경계 보안과 다중 서버 분산 (`02:59` ~ `05:53`)

#### `p.7` STEP 02 위치 확인 : 경계 보안 & 다중 서버 (20초)
**핵심 키워드**: `가상 사설망(VPC) 3계층` · `웹 방화벽(WAF) & ALB 403` · `다중 가용영역 분산` · `오토 스케일링(ASG)`

> 다음은 **STEP 2 경계 보안과 다중 서버 분산** 구간입니다.
> 외부 공격을 입구에서 막아내는 **웹 방화벽(WAF)**과 **ALB 로드밸런서 403 차단**, 내부 서버를 숨기는 **가상 사설망(VPC) 3계층**, 그리고 **다중 가용영역 분산**과 **오토 스케일링(ASG) 자동 확장** 구조를 차례로 확인하겠습니다.

#### `p.8` 4. VPC 네트워크 격리 : Public · Private App · Isolated DB 3계층 (30초)
**핵심 키워드**: `Public(ALB·NAT 게이트웨이)` · `Private App(EC2)` · `Isolated DB(RDS 3306)` · `Gateway Endpoint`

> 다음은 **네트워크 격리 구조**입니다.
> 가상 사설망(VPC) 내부를 3계층으로 나누어 외부 인터넷에 노출되는 자원은 Public 서브넷의 **ALB 로드밸런서**와 **NAT 게이트웨이**로 한정했습니다.
> EC2 웹 서버는 Private 서브넷에 숨겼고, RDS는 인터넷 경로가 없는 **격리 서브넷**에 두어 EC2 보안 그룹의 `3306` 포트만 허용했으며, S3와 DynamoDB 통신은 무료 **Gateway Endpoint**로 직결했습니다.

#### `p.9` 5. 경계 보안 ① : API Gateway 우회 접속 시 ALB 403 차단 (25초)
**핵심 키워드**: `단일 진입점 강제` · `X-Origin-Verify 비밀 헤더` · `ALB 로드밸런서 403 차단`

> 다음은 **우회 접속 차단 구조**입니다.
> 모든 요청이 정문 API Gateway를 거치도록, API Gateway가 매 요청마다 Secrets Manager의 `X-Origin-Verify` 비밀 헤더를 자동으로 붙입니다.
> **ALB 로드밸런서** 리스너는 이 헤더를 검사해 일치하는 요청만 EC2로 통과시키고, 로드밸런서 주소로 직접 들어오는 우회 접근은 즉시 `403`으로 차단합니다.

#### `p.10` 5. 경계 보안 ② : 웹 방화벽(WAF) SQL 삽입 공격 차단 (25초)
**핵심 키워드**: `웹 방화벽(WAF)` · `SQL 삽입 공격(SQLi) 차단` · `/api/submit 예외 분리`

> 다음은 **웹 방화벽(WAF) 경계 방어**입니다.
> **ALB 로드밸런서** 앞단에 연결된 **웹 방화벽(WAF)**은 관리형 규칙으로 **SQL 삽입 공격(SQLi)**과 주요 웹 취약점을 입구에서 차단하고, 분당 1,500회 속도 제한을 적용합니다.
> 다만 학생이 제출하는 코드 안에는 따옴표나 SQL 키워드가 자연스럽게 들어갈 수 있어 `/api/submit` 경로만 예외로 두고, 백엔드 파라미터 바인딩과 채점 샌드박스가 안전을 전담하도록 역할을 나눴습니다.

#### `p.11` 6. 트래픽 분산(ALB) : 다중 가용영역 EC2 2대 고르게 분산 (20초)
**핵심 키워드**: `다중 가용영역(1a·1b)` · `대상 그룹 2/2 정상` · `고르게 분산`

> 다음은 **트래픽 분산 부분**입니다.
> 검문을 통과한 정상 요청은 서로 다른 두 가용영역(`1a`, `1b`)에 배치된 정상 상태 EC2 2대로 고르게 나뉘어 전달됩니다.
> 실제 사이트에서 20회 분산 테스트를 실행하면 각 EC2가 응답에 자신의 가용영역 정보를 실어 보내므로 두 서버로 고르게 분산되는 것을 바로 확인할 수 있습니다.

#### `p.12` 7. 탄력성(Auto Scaling) : 부하 시 EC2 2대 → 최대 6대 자동 증설 (25초)
**핵심 키워드**: `오토 스케일링(ASG) 2→6대` · `CPU 40% / 지연 1.5초` · `DB 연결 상한 보호`

> 다음은 **자동 확장, 탄력성 부분**입니다.
> CPU 사용률 40% 초과 또는 응답 시간 1.5초 지연이 감지되면 **오토 스케일링(ASG)**이 EC2를 2대씩 최대 6대까지 자동으로 늘립니다.
> 이때 최대 6대가 동시에 가동돼도 데이터베이스 연결이 넘치지 않도록, EC2 1대당 DB 연결 풀을 8개로 제한해 소형 RDS 최대 66연결 한도 아래(`48 < 66`)로 안전하게 보호합니다.

#### `p.13` ▶ [영상 ②] 실증 시연 ② : 웹 방화벽(WAF) 403 · ALB 분산 · 대상 그룹 & ASG (29초)
> 재생 파일: [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) *(28.6s)*

- **보이스오버**:
  - *(0~11초 WAF 차단)* "**웹 방화벽(WAF)** 관리형 규칙 화면입니다. SQL 삽입 공격 요청을 보내면 즉시 `BLOCK` 차단 로그가 기록됩니다."
  - *(11~17초 ALB 분산)* "웹에서 분산 테스트 20회를 실행하면 `1a`와 `1b` 두 가용영역 EC2로 고르게 분산됩니다."
  - *(17~29초 대상 그룹 & ASG)* "EC2 대상 그룹에서 2대 모두 `Healthy` 정상 상태이고, 오토 스케일링(ASG)도 2~6대 이중 확장 정책이 적용돼 있습니다."

---

### STEP 03 · 채점 분리 : SQS · Lambda · DB (`05:53` ~ `08:16`)

#### `p.14` STEP 03 위치 확인 : 채점 분리 (SQS · Lambda · DynamoDB) (15초)
**핵심 키워드**: `언어별 비동기 메시지 큐(SQS)` · `Lambda 4+4+2 분리` · `VPC 밖 → DynamoDB 직접 기록`

> 다음은 **STEP 3 채점 분리** 구간입니다.
> 웹 서버가 채점 완료까지 기다리지 않고 언어별 **비동기 메시지 큐(SQS)**에 작업만 넘기면, `4+4+2`로 자원 분리된 **VPC 밖 Lambda**가 격리 채점을 수행하고 **DynamoDB**에 결과를 직접 기록하는 구조입니다.

#### `p.15` 8. 비동기 큐(SQS) 분리 & Lambda 4+4+2 동시성 자원 분리 (40초)
**핵심 키워드**: `Lambda 한도 10` · `Python 4 + Node.js 4 + 예비 2` · `비동기 메시지 큐(SQS) 분리`

> 다음은 **비동기 메시지 큐(SQS)와 Lambda 자원 분리 구조**입니다.
> 현재 계정의 Lambda 전체 동시 실행 한도는 최대 10개여서 이를 **`4 + 4 + 2`로 나누어 자원을 분리**했습니다.
> Python 큐에 최대 4개, Node.js 큐에 최대 4개만 배정해 한쪽 언어 채점이 몰려도 다른 언어가 밀리지 않게 했고, 나머지 2개는 채점 큐에 할당하지 않고 비워둬서 **실시간 코드 테스트와 SOAR 보안 자동 대응**이 항상 즉시 실행되도록 보장했습니다.

#### `p.16` 9. [실제 코드 ↔ 결과] EC2 → SQS 큐 전송 & Lambda → DynamoDB 직접 기록 (35초)
**핵심 키워드**: `send_message` · `update_item 조건부 쓰기` · `중복 방지(멱등성)`

> 다음은 **실제 SDK 연동 코드와 멱등성 보장 구조**입니다.
> 왼쪽 코드에서 EC2는 `send_message`로 SQS 큐에 작업만 넣고 즉시 `PENDING` 대기 응답을 반환해 웹 서버 부하를 없앱니다.
> 오른쪽 Lambda는 채점 후 EC2를 거치지 않고 **DynamoDB `update_item`**으로 결과를 직접 쓰며, 이때 `ConditionExpression` 조건으로 `PENDING` 상태일 때만 1회 갱신되도록 제한해 중복 메시지가 와도 결과가 덮어써지지 않는 **멱등성**을 보장했습니다.

#### `p.17` 9. Python & Node.js 실시간 채점 실증 & 성공률 100% (30초)
**핵심 키워드**: `Python · Node.js 독립 Lambda` · `성공률 100%` · `VPC 밖 배치 이유 2가지`

> 다음은 **Python과 Node.js 실제 채점 실행 결과**입니다.
> 언어별로 전용 Lambda를 따로 두어 서로 다른 실행 환경이 충돌하지 않게 했고, CloudWatch 모니터링에서도 **오류 0건, 성공률 100%**를 확인했습니다.
> 참고로 채점 Lambda를 **VPC 밖에 둔 이유는 두 가지**입니다.
> VPC 안에 넣으면 네트워크 연결(`ENI`) 때문에 초기 실행이 느려지고, 악성 코드가 뚫렸을 때 내부 데이터베이스 망에 접근할 위험이 생기기 때문입니다.

#### `p.18` 10. 실제 AWS 배포 중 발견해 고친 Node.js Lambda 버그 (20초 · *단축 시 10초*)
**핵심 키워드**: `callback 인자 충돌` · `타입 검사 + 실패 격리 큐(DLQ) 복구`

> 다음은 **Node.js Lambda 트러블슈팅 사례**입니다.
> AWS Lambda가 호출 시 3번째 인자로 `callback` 함수를 자동 전달하는데 기존 코드의 테스트용 S3 인자와 충돌해 오류가 발생했습니다.
> 3번째 인자가 함수인지 먼저 확인하는 안전장치를 넣어 해결했고, 당시 **실패 격리 큐(DLQ)**로 빠졌던 작업들도 재투입(`Redrive`)해 유실 없이 복구되는 것을 확인했습니다.

#### `p.19` ▶ [영상 ③] 실증 시연 ③ : Lambda 함수 분리 · 멀티 언어 채점 & DynamoDB (28초)
> 재생 파일: [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) *(28.3s)*

- **보이스오버**:
  - *(0~4초 Lambda 콘솔)* "AWS 콘솔에서 Python과 Node.js 채점 Lambda가 각각 독립 함수로 배포된 화면입니다."
  - *(4~18초 웹 멀티 언어 채점)* "웹에서 Python과 JavaScript 정답 코드를 제출하면 큐를 거쳐 각각 `67ms`, `235ms` 만에 정답(`ACCEPTED`) 처리됩니다."
  - *(18~28초 DynamoDB)* "방금 채점된 두 건이 DynamoDB 테이블에 언어와 상태, RDS 동기화 플래그까지 즉시 기록된 모습입니다."

---

### STEP 04 · 장애 복원 · 보안 자동화 · 관측 (`08:16` ~ `12:17`)

#### `p.20` STEP 04 위치 확인 : 장애 복원 · 보안 자동화 · 관측/알림 (15초)
**핵심 키워드**: `실패 격리 큐(DLQ) & RDS 무중단` · `3중 샌드박스 · SOAR 보안 자동 대응` · `CloudWatch → SNS → 이메일`

> 마지막 **STEP 4 장애 복원, 보안 자동화, 관측·알림** 구간입니다.
> 실패 격리 큐와 데이터베이스 장애 우회, 3중 샌드박스 및 **SOAR 보안 자동 대응**, 그리고 CloudWatch에서 **SNS**를 통해 관리자 메일로 이어지는 실시간 경보 흐름을 확인하겠습니다.

#### `p.21` 11. 장애 복원 ① : 실패 작업 격리(DLQ) & Redrive(재투입 복구) (30초)
**핵심 키워드**: `2회 재시도` · `실패 격리 큐(DLQ)` · `Redrive 100% 복구`

> 다음은 **실패 작업 격리와 복구 구조**입니다.
> Lambda 채점 중 오류가 나면 SQS가 최대 2회까지 자동 재시도하고, 2회 연속 실패한 작업은 다른 정상 채점을 막지 않도록 **실패 격리 큐(DLQ)**로 분리합니다.
> 원인 조치 후 콘솔이나 관리자 화면에서 재투입(`Redrive`)을 실행하면 본 큐로 돌아가 정상 `ACCEPTED`로 복구됩니다.

#### `p.22` 12. 장애 복원 ② : RDS 장애 시 Degraded Mode(임시 우회) 무중단 채점 (35초)
**핵심 키워드**: `회로 차단기(Circuit Breaker) 25초` · `메모리 캐시 + DynamoDB 연속 채점` · `복구 후 자동 동기화`

> 다음은 **데이터베이스 장애 시 무중단 연속 채점 구조**입니다.
> RDS 장애가 감지되면 **회로 차단기**가 25초간 작동해 에러 대기를 막고, 즉시 메모리 캐시(`TTLCache`)와 DynamoDB 기반 비상 모드로 전환됩니다.
> 덕분에 데이터베이스가 멈춰 있어도 문제 조회와 코드 채점이 중단 없이 통과되며, 복구되면 백그라운드 워커가 미반영 이력을 자동으로 동기화합니다.

#### `p.23` 13. 3중 보안 샌드박스 & SOAR(보안 자동 대응) (35초)
**핵심 키워드**: `1차 구문 분석(AST) · 2차 자원 제한 · 3차 격리` · `3회 누적 → SOAR 보안 자동 대응` · `60초 403`

> 다음은 **3중 보안 샌드박스와 자동 대응 구조**입니다.
> Lambda 내부에서 **1차 구문 분석(AST)**, **2차 OS 자원 제한**, **3차 독립 서브프로세스** 실행의 3중 샌드박스로 위험 코드를 막습니다.
> 여기에 보안 차단이 3회 누적되면 EventBridge가 **SOAR 보안 자동 대응** Lambda를 호출해, 4번째 요청부터 60초간 계정을 `403`으로 자동 차단합니다.

#### `p.24` 14. 운영 기능 : 공유 요청 제한(429) · 출제 검증 · 알고리즘 대회(ICPC) (20초 · *단축 시 10초*)
**핵심 키워드**: `DynamoDB 공유 429 제한` · `Workflow 자동 검증` · `알고리즘 대회(ICPC) · 관리자 해제`

> 다음은 **운영 편의와 대회 기능**입니다.
> 다중 EC2 환경에서도 DynamoDB 공유 카운터로 분당 20회 요청 제한(`429`)을 일관되게 적용하고, 새 문제는 검증 Lambda를 통과해야만 공개됩니다.
> 또한 오답 시 20분 패널티가 붙는 실시간 **알고리즘 대회(ICPC)** 모드와 관리자 차단 해제 기능도 지원합니다.

#### `p.25` 15. 관측성 ① : CloudWatch 통합 대시보드 & Logs Insights 실시간 분석 (15초)
**핵심 키워드**: `CloudWatch 단일 대시보드` · `Logs Insights 30건 즉시 집계`

> 다음은 **통합 관제와 로그 분석**입니다.
> EC2 CPU부터 Lambda 호출·정답·시간초과·보안차단 지표까지 **CloudWatch** 단일 대시보드에 통합했고, `Logs Insights`로 언어별 최근 판정 통계를 즉시 집계합니다.

#### `p.26` 15. 관측성 ② : 보안 위반 1건 발생 → CloudWatch 경보 → SNS 이메일 수신 (15초)
**핵심 키워드**: `보안 차단 1건 이상` · `CloudWatch 경보` · `SNS → Gmail 수신`

> 다음은 **실시간 경보 알림**입니다.
> 보안 차단 지표가 단 1건만 기록돼도 CloudWatch 경보가 `ALARM` 상태로 전환되어 **SNS**를 통해 관리자 메일로 즉시 경보를 발송합니다.

#### `p.27` 16. 코드형 인프라(IaC) · 비밀키 분리 · 운영 최적화 (35초)
**핵심 키워드**: `CloudFormation 104개 리소스` · `Secrets Manager 분리` · `S3 수명주기 · 단일 NAT` · `테스트 34/34 통과`

> 마지막으로 **코드형 인프라(IaC)와 운영 최적화**입니다.
> 전체 **104개 AWS 리소스를 CloudFormation 2개 템플릿으로 코드화**해 일괄 배포·삭제가 가능하게 했고, 모든 비밀키는 **Secrets Manager**에 분리했습니다.
> 또한 S3 로그 자동 만료와 개발환경 단일 **NAT 게이트웨이**로 비용을 줄였으며, 사전 백 데이터 적재·관리자 권한 분리·**단위 테스트 34개 전체 통과**까지 검증을 마쳤습니다.
> 이제 마지막 실증 영상을 보시겠습니다.

<details>
<summary>이 슬라이드 용어 (2개)</summary>

- `IaC` : Infrastructure as Code, 코드형 인프라
- `NAT` : Network Address Translation, 아웃바운드 게이트웨이

</details>

#### `p.28` ▶ [영상 ④] 실증 시연 ④ : 대회/표절 · RDS 25초 장애 복구 · SOAR · CloudWatch & Gmail (41초)
> 재생 파일: [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) *(40.6s)*

- **보이스오버**:
  - *(0~9초 대회 & 표절 탐지)* "사전 적재된 **알고리즘 대회(ICPC)** 스코어보드와, 코드 **구문 분석(AST)** 기반으로 표절 의심 쌍을 100% 탐지하는 화면입니다."
  - *(9~17초 RDS 25초 장애)* "RDS 장애를 발생시키면 비상 모드로 전환되지만, 문제 열람과 채점은 중단 없이 이어집니다."
  - *(17~31초 보안 차단 & CloudWatch 경보)* "`os.system` 위험 코드 차단 시 CloudWatch 대시보드에 집계되고 경보 상태(`ALARM`)로 즉시 전환됩니다."
  - *(31~41초 Gmail 수신)* "실제 Gmail 수신함에 `ALARM`과 **SOAR 보안 자동 대응** 차단 메일이 도착한 화면까지 확인하실 수 있습니다."

---

### 마무리 & Q&A (`12:02` ~ `12:17`+)

#### `p.29` Thank you! (15초)
> 정리하면 이 프로젝트는 코드 채점 기능 위에 **경계 보안·다중 분산·비동기 격리·무중단 장애 복원·자동 관제 알림**까지 전 과정을 **코드형 인프라(IaC)**로 완성한 AWS 클라우드 아키텍처입니다.
> 경청해 주셔서 감사합니다.
> 질문 받겠습니다.

---

👉 **Q&A 예상 질문 40선**: [PRESENTATION_QNA_40.md](file:///Users/hun/Online_Code_Judge/docs/PRESENTATION_QNA_40.md) · **인터랙티브 프롬프터**: [발표자_대본.html](file:///Users/hun/Online_Code_Judge/docs/%EB%B0%9C%ED%91%9C%EC%9E%90_%EB%8C%80%EB%B3%B8.html)

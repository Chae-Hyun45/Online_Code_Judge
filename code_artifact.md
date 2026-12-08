# ☁️ 클라우드 컴퓨팅 주차별 학습 주제 및 프로젝트 구현 가이드

> **📌 기말 개인 프로젝트 핵심 평가 및 주의사항 (강의 안내 기준)**
> * **평가 요소 (총 100점):** 사용한 서비스의 수(25점) · 서비스의 적절성(25점) · 서비스의 완성도(20점) · 서비스 간 연계도(20점) · 실시간 시연 여부(10점)
> * **설계 원칙:** EC2 하나만으로 모든 기능을 구현하는 단순한 형태는 지양하고, 다양한 AWS 서비스를 유기적으로 연계해야 합니다. (보안 모범 사례 적용 필수: 프라이빗 서브넷 격리, 최소 권한 IAM 등)
> * **필수 제출물:** 공식 AWS 아키텍처 아이콘([AWS Architecture Icons](https://aws.amazon.com/ko/architecture/icons/))을 활용해 구성한 아키텍처 다이어그램 제시
> * **참고:** 기존 개인/팀 프로젝트를 AWS로 이전해도 무방하나, 팀 프로젝트의 경우 동작 및 AWS 구성이 동일할 경우 감점 대상입니다.

---

## 📅 주차별 전체 학습 진도 및 핵심 서비스 (1주차 ~ 13주차)

| 주차 | 모듈 / 주제 | 학습한 주요 AWS 서비스 및 핵심 개념 | 실습(Lab) 및 프로젝트 구현 활용 포인트 |
| :--- | :--- | :--- | :--- |
| **1주차** | **강의 소개 및 네트워크 기초**<br>(Module 1 시작) | • 클라우드 컴퓨팅 개요, 평가 기준, AWS 아카데미 안내<br>• **CIDR (Classless Inter-Domain Routing)** 표기법 | • VPC 및 퍼블릭/프라이빗 서브넷 대역 설계를 위한 IP 주소 할당 계산 |
| **2주차** | **클라우드 아키텍팅 소개**<br>(Module 1~2) | • 클라우드 서비스 모델(**IaaS, PaaS, SaaS**) 및 배포 모델<br>• **AWS Well-Architected Framework 6대 원칙** (운영 우수성, 보안, 안정성, 성능 효율성, 비용 최적화, 지속 가능성)<br>• 리전(Region), 가용 영역(AZ), 엣지 로케이션 선택 기준 | • 느슨한 결합(ELB), CloudWatch 기반 자동 장애 복구, **Amazon CloudFront**를 활용한 글로벌 정적/동적 콘텐츠 캐싱 및 배포 |
| **3주차** | **액세스 보안 기초**<br>(Module 3) | • **AWS 공동 책임 모델** (클라우드 '자체의' 보안 vs 클라우드 '내부의' 보안)<br>• **IAM** (사용자, 그룹, 역할, 자격 증명 기반/리소스 기반 정책, JSON 구조)<br>• 정책 평가 로직(명시적 거부 우선), 최소 권한의 원칙, MFA | • 루트 계정 사용 자제, EC2에 액세스 키 대신 **IAM 역할(Role)** 연결, 부서/기능별 IAM 그룹 권한 분리 |
| **4주차** | **스토리지 계층 추가**<br>(Module 4) | • **Amazon S3** (버킷 정책, 정적 웹 사이트 호스팅, CORS)<br>• 스토리지 클래스 (Standard, IA, Glacier 등) 및 수명 주기 정책<br>• 버전 관리, 객체 잠금, **교차 리전 복제(CRR)** 및 동일 리전 복제(SRR)<br>• 데이터 암호화 (SSE-S3, SSE-KMS, 클라이언트 측 암호화) | • **[카페 랩 V1]** S3 정적 웹 사이트 호스팅 구현, IAM 그룹별 S3 폴더 접근 제어, 버전 관리 및 수명 주기 자동화 |
| **5주차** | **컴퓨팅 계층 추가**<br>(Module 5) | • **Amazon EC2** (인스턴스 패밀리/크기, 수명 주기, 메타데이터, 사용자 데이터)<br>• **AMI (Amazon Machine Image)** 생성 및 타 리전 복사<br>• 구매 옵션 (온디맨드, 예약 인스턴스, Savings Plans, 스팟 인스턴스)<br>• 블록 스토리지(**Amazon EBS**, 스냅샷) vs 파일 스토리지(**Amazon EFS**, NFSv4/포트 2049)<br>• 기타 컴퓨팅 옵션 소개: **AWS Lambda**, **Elastic Beanstalk**, 컨테이너(ECS) | • **[카페 랩 V2]** EC2 기반 동적 웹 애플리케이션 구축, 골든 AMI 생성 후 다른 리전으로 복제 배포, EFS를 통한 다중 인스턴스 파일 공유 |
| **6주차** | **데이터베이스 계층 추가**<br>(Module 6) | • 관계형 DB(**Amazon RDS**, **Amazon Aurora**) vs 비관계형 DB(**Amazon DynamoDB**)<br>• RDS 고가용성(**Multi-AZ** 자동 장애 조치) 및 확장성(**읽기 전용 복제본**)<br>• DB 백업/복원, 스냅샷 복사를 통한 암호화 전환, 교차 리전 백업<br>• 인메모리 캐싱(**Amazon ElastiCache**) 및 마이그레이션(**AWS DMS**) | • **[카페 아키텍처 V3]** 웹 서버(EC2)와 데이터베이스 계층 분리, 프라이빗 서브넷 내 RDS 배치 및 Multi-AZ 구성 |
| **7주차** | **네트워킹 환경 구축**<br>(Module 7) | • **Amazon VPC** 구조 (CIDR, 퍼블릭/프라이빗 서브넷, 라우팅 테이블)<br>• **인터넷 게이트웨이(IGW)** vs **NAT 게이트웨이** vs VPC 엔드포인트<br>• 보안 그룹(**Security Group**, 상태 저장/Stateful) vs **NACL** (상태 비저장/Stateless)<br>• **배스천 호스트(Bastion Host)** 및 VPC 흐름 로그(Flow Logs) | • **[카페 랩 V4]** 웹/앱 서버를 프라이빗 서브넷으로 격리, 아웃바운드 패치용 NAT 게이트웨이 및 관리자 접속용 배스천 호스트 구축 |
| **8주차** | **중간고사** | • Module 1 ~ 7 이론 및 아키텍처 설계 평가 | - |
| **9주차** | **네트워크 연결**<br>(Module 8) | • **VPC 피어링(Peering)** (전이적 피어링 불가 제약 이해)<br>• **AWS Transit Gateway** (허브 앤 스포크 방식의 대규모 다중 VPC/온프레미스 연결)<br>• 하이브리드 네트워킹: **AWS Site-to-Site VPN**, **AWS Direct Connect (DX)**<br>• 네트워크 장애 조치(Failover) 및 고가용성 라우팅 설계 | • 기능/환경별(개발/운영) 다중 VPC 분리 및 피어링/Transit Gateway를 통한 내부 통신 연결 |
| **10주차** | **사용자/앱/데이터 액세스 보안**<br>(Module 9) | • 대규모 자격 증명 및 권한 관리 (**AWS Organizations**, SCP, IAM Identity Center/SSO)<br>• 임시 보안 자격 증명(**AWS STS**) 및 교차 계정 역할 위임<br>• 애플리케이션 및 데이터 계층 보안 (**AWS KMS** 키 관리, **AWS Secrets Manager**, **AWS WAF**, **AWS Shield**) | • **[카페 아키텍처 V5]** DB 자격 증명 하드코딩 제거(Secrets Manager 활용), 역할 위임 기반 세분화된 액세스 제어 |
| **11주차** | **휴강 / 보강 주간** | *(강의 노트 없음)* | - |
| **12주차** | **모니터링, 탄력성 및 고가용성**<br>(Module 10) | • **Amazon CloudWatch** (지표/Metrics, 중앙 집중식 로그, 경보/Alarms, 대시보드)<br>• **AWS CloudTrail** (API 호출 감사 로깅)<br>• **ELB (Elastic Load Balancing)** (ALB, NLB, GWLB 비교 및 상태 확인)<br>• **Amazon EC2 Auto Scaling** (시작 템플릿, 조정 정책: 동적/예약/예측 조정) | • **[카페 아키텍처 V6]** 다중 AZ 환경에서 **ALB + Auto Scaling Group**을 결합해 트래픽 급증 및 인스턴스 장애에 자동 대응하는 무중단 아키텍처 완성 |
| **13주차** | **아키텍처 자동화**<br>(Module 11) | • **IaC (Infrastructure as Code)** 개념 및 이점<br>• **AWS CloudFormation** (템플릿 주요 섹션: Resources[필수], Parameters, Mappings, Conditions, Outputs)<br>• 스택(Stack) 생성/업데이트/삭제 및 드리프트 감지<br>• SDLC(소프트웨어 개발 수명 주기) 자동화 및 CI/CD 개념 | • 반복적인 인프라 구축을 CloudFormation 템플릿(YAML/JSON)으로 코드화하여 일관된 환경 배포 및 관리 |

---

## 🏗️ 프로젝트 구현을 위한 아키텍처 고도화 로드맵 (카페 시나리오 V1 → V6)

강의 전반에 걸쳐 진행한 **카페(Cafe) 웹 애플리케이션 아키텍처 진화 과정**을 프로젝트 설계의 기본 뼈대로 삼고, 여기에 수업에서 언급된 추가 서비스들을 조합하면 높은 점수를 받을 수 있습니다.

1. **V1 (정적 웹 호스팅):** **Amazon S3**에 프론트엔드 정적 리소스(HTML/CSS/JS, 이미지)를 배포하고 버킷 정책으로 보안 설정
2. **V2 (동적 컴퓨팅 확장):** **Amazon EC2**에 백엔드 서버를 구축하고, 설정이 완료된 상태로 **골든 AMI**를 생성해 복제 배포 준비
3. **V3 (계층 분리 및 DB 도입):** 애플리케이션 계층과 데이터 계층을 분리하여 **Amazon RDS**(관계형) 또는 **DynamoDB**(NoSQL) 연동
4. **V4 (네트워크 망 분리 및 보안):** **Amazon VPC** 내 퍼블릭 서브넷(ALB, NAT Gateway, Bastion Host)과 프라이빗 서브넷(EC2 웹/앱 서버, RDS)을 엄격히 분리하고 **보안 그룹 / NACL**로 최소 권한 통신 허용
5. **V5 (심화 보안 및 자격 증명 관리):** EC2에 **IAM 역할(Role)**을 부여하고, DB 접속 정보는 **Secrets Manager**로 관리, 데이터는 **KMS**로 암호화
6. **V6 (고가용성 · 탄력성 · 자동화 완성):**
   * **고가용성/탄력성:** 2개 이상의 가용 영역(Multi-AZ)에 걸쳐 **ALB + Auto Scaling** 구성
   * **운영/알림:** **Amazon CloudWatch** 경보와 **Amazon SNS**를 연동해 장애/임계치 초과 시 실시간 알림 전송
   * **성능/배포 자동화:** **CloudFront**(CDN) 적용 및 **CloudFormation**(IaC) 또는 CI/CD 파이프라인 연계
# AWS Management Console 포함 시연 영상 촬영 스토리보드 (다중 버전)

> **교수님 가이드 반영**:
> - 백 데이터 사전 적재 ([scripts/seed_demo_data.py](file:///Users/hun/Online_Code_Judge/scripts/seed_demo_data.py) 실행 완료)
> - **실제 AWS Management Console + Gmail(`kimch4577@gmail.com`) 화면 포함**
> - **다중 버전 제작 완료**: 발표 삽입용 **4클립(`01`~`04`)** + 통합 풀 요약본(**`00_full_demo.mp4`**)

---

## 녹화 완료 파일 — STEP 01~04 HTML 삽입용 (`docs/videos/`)

| 파일 | 크기 | HTML 위치 | 실제 녹화된 화면 (웹 + **AWS Console** + **Gmail**) |
| :--- | :---: | :---: | :--- |
| [part1_architecture_iac.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part1_architecture_iac.mp4) | `4.6MB` | **STEP 01 끝** (p.5 직후) | **CloudFormation** 2-스택(65리소스) → **VPC Resource Map**(3계층 6서브넷·Gateway EP) → **Secrets Manager** → HTTPS 웹 앱(EC2 ID) |
| [part2_edge_alb_asg.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part2_edge_alb_asg.mp4) | `5.3MB` | **STEP 02 끝** (p.11 직후) | WAF SQLi `403` → **AWS WAFv2 Console**(`Sampled requests` `SQLi` `BLOCK` 8건) → **ALB 20회 50:50 분산** → **EC2 Target Group `2/2 Healthy`** → **ASG** 정책 |
| [part3_sqs_lambda_ddb.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part3_sqs_lambda_ddb.mp4) | `10MB` | **STEP 03 끝** (p.16 직후) | **SQS 3개 큐** → **Python/JS Lambda 트리거(`최대 동시성: 4`)** & 모니터링 100% → Py `67ms`·JS `235ms` AC → **DynamoDB Explore Items** |
| [part4_resilience_soar_gmail.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/part4_resilience_soar_gmail.mp4) | `4.2MB` | **STEP 04 끝** (p.24 직후) | 실시간 대회 · `P1` 표절 100% → **RDS 25초 장애(`Degraded Mode`) & 복구** → `os.system` 차단 → **CloudWatch 대시보드/경보** → **Gmail `OK -> ALARM` 메일 직접 열람** |
| [00_full_demo.mp4](file:///Users/hun/Online_Code_Judge/docs/videos/00_full_demo.mp4) | `317KB` | `G` 키 비상 요약 (~33초) | CloudFormation `UPDATE_COMPLETE`부터 WAF·웹·SQS·DynamoDB·CloudWatch·**Gmail 경보**까지 1회 압축 투어 |

*(초기 분할 녹화본 `01_edge_waf_403.mp4` ~ `04_soar_cw_gmail.mp4`도 동일 폴더에 백업 보관됨.)*

> **참고**: ALB HTTP 직접 우회(`403`)는 Chrome의 자동 HTTPS 업그레이드 때문에 브라우저 녹화에서 제외됐으므로, 필요 시 터미널 `curl -i http://online-judge-alb-493936406.us-east-1.elb.amazonaws.com/api/health`로 5초만 보충하세요.

---

## 0. 촬영 전 3분 준비 (필수!)

1. **AWS 배포 확인** (이미 배포된 경우 스킵):
   ```bash
   ENV=dev ADMIN_CIDR="$(curl -s https://checkip.amazonaws.com)/32" ALERT_EMAIL="본인이메일@gmail.com" bash scripts/deploy.sh
   ```
2. **백 데이터 원클릭 사전 적재** *(RDS·DynamoDB·WAF·CloudWatch 그래프를 진짜 데이터로 채움)*:
   ```bash
   python3 scripts/seed_demo_data.py "https://<API_GW_ID>.execute-api.us-east-1.amazonaws.com"
   ```
3. **브라우저 탭 6개 미리 열어두기** (로그인 완료 상태):
   - 탭 1: **웹 앱** (`https://<API_GW_ID>.execute-api.us-east-1.amazonaws.com`, 데모 로그인 완료)
   - 탭 2: **AWS Console → WAF & Shield** (`online-judge-alb-waf` → `Overview / Sampled requests`)
   - 탭 3: **AWS Console → SQS** (`online-judge-judge-python`, `javascript`, `dlq`) + **Lambda**
   - 탭 4: **AWS Console → DynamoDB** (`online-judge-submissions` → `Explore table items`)
   - 탭 5: **AWS Console → CloudWatch** (Dashboard `online-judge-dashboard` & Logs Insights & Alarms)
   - 탭 6: **AWS Console → CloudFormation** (`online-judge-network`, `online-judge-platform` `CREATE_COMPLETE`) + **Gmail 수신함**
4. **녹화 도구**: macOS 내장 **`Cmd + Shift + 5`**(선택 영역 기록, 1920×1080 권장) 또는 QuickTime / OBS.

---

## 1. 버전 A — 발표 삽입용 4클립 (총 2분 30초, 12분 발표 최적)

| 클립 파일명 | 길이 | 보여줄 내용 (웹/터미널 → **실제 AWS Management Console**) |
| :--- | :---: | :--- |
| **`01_edge_waf_403.mp4`** | **35초** | ① 터미널 `curl -i http://<ALB_DNS>/api/health` → **`403` (직접 우회 차단)**<br>② 브라우저 `https://<API_GW>/api/problems?id=1'+OR+'1'='1` → **`403` (WAF SQLi 차단)**<br>③ **AWS WAF Console** 전환 → `Sampled requests` 새로고침 → 방금 차단된 SQLi 요청과 그래프 확인 |
| **`02_alb_sqs_lambda_ddb.mp4`** | **45초** | ① 웹 앱 `[ALB 분산 테스트 (20회)]` 클릭 → `1a/1b` 50:50 그래프 확인<br>② **EC2 Target Group Console** → `2/2 Healthy` 확인<br>③ 웹 앱에서 Python `P2` + JavaScript `P1` 제출 → `ACCEPTED 4/4` 확인<br>④ **DynamoDB Console (`Explore items`)** 새로고침 → 방금 기록된 `status=ACCEPTED`, `language`, `rds_synced=true` 확인 |
| **`03_resilience_dlq_rds.mp4`** | **40초** | ① **SQS Console**에서 DLQ 메시지 1건 확인 → `Start DLQ redrive` 클릭 → 본 큐 재투입 후 DLQ `0` 확인<br>② 웹 앱에서 `RDS 장애 시뮬레이션` 실행 → 비상 모드(Degraded Mode) 중 코드 제출·`ACCEPTED` 통과 → 복구 후 누적 동기화 로그 확인 |
| **`04_soar_cw_sns.mp4`** | **30초** | ① 웹 앱에서 `os.system` 악성코드 제출 → `SECURITY_BLOCKED` 확인 (3회 누적 계정 `eve_attacker`는 `403` 차단)<br>② **DynamoDB Console** → `cooldown#...` 항목 확인<br>③ **CloudWatch Console** → `online-judge-dashboard` 그래프 & `Logs Insights` 쿼리 실행 결과 확인<br>④ **Gmail** → `ALARM: online-judge-security-blocked` 수신 메일 확인 |

---

## 2. 버전 B — 풀 시연 영상 (약 4분 30초, 제출/백업용)

위 4클립을 하나로 이어 붙이되 앞뒤에 2장면만 추가합니다:
- **오프닝 (30초)**: **CloudFormation Console** (`online-judge-network`, `online-judge-platform` `CREATE_COMPLETE`) + **VPC Resource Map** (3계층 6서브넷 + Gateway Endpoint) + **Secrets Manager** (`online-judge/app-secrets`) 투어.
- **본편 (3분 30초)**: 클립 01 → 02 → 03 → 04 연속 진행 (백 데이터가 채워진 리더보드·실시간 대회 스코어보드·표절 검사 결과 10초 포함).
- **클로징 (30초)**: **Athena Console** (`online-judge-audit` 워크그룹에서 `verdict-distribution-by-day` 쿼리 1회 실행) + **S3 Logs 버킷** `submissions/YYYY/MM/DD/` 및 7일 Glacier 수명주기 규칙 확인.

---

## 3. 촬영 팁 (교수님 인상 극대화)
- **마우스 커서를 천천히 움직이고, 콘솔에서 핵심 숫자/배지(`403`, `2/2 Healthy`, `MaximumConcurrency: 4`, `ALARM`, `CREATE_COMPLETE`) 위에서 2초씩 멈추기.**
- 영상 재생 중 발표자가 직접 말로 설명할 것이므로 **영상 자체는 무음(마이크 끄기)**으로 녹화하는 편이 발표장에서 훨씬 깔끔합니다.
- 촬영 종료 후 예산 보호를 위해 당장 안 쓸 경우 `bash scripts/teardown.sh` 실행을 잊지 마세요.

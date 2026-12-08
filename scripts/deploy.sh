#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT_NAME="${PROJECT_NAME:-online-judge}"
ENV_MODE="${ENV:-dev}"
REGION="${AWS_REGION:-${AWS_DEFAULT_REGION:-us-east-1}}"
KEY_NAME="${KEY_NAME:-vockey}"
ALERT_EMAIL="${ALERT_EMAIL:-}"
SECRETS_FILE="${ROOT_DIR}/.deploy-secrets.env"

NETWORK_STACK="${PROJECT_NAME}-network"
PLATFORM_STACK="${PROJECT_NAME}-platform"

echo "==> [1/6] Checking AWS identity & Sandbox IAM roles in ${REGION}..."
ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"
if [[ -z "${LAB_ROLE_ARN:-}" ]]; then
  if aws iam get-role --role-name lambda-run-role >/dev/null 2>&1; then
    LAB_ROLE_ARN="arn:aws:iam::${ACCOUNT_ID}:role/lambda-run-role"
  else
    LAB_ROLE_ARN="arn:aws:iam::${ACCOUNT_ID}:role/LabRole"
  fi
fi
if [[ -z "${LAB_INSTANCE_PROFILE_NAME:-}" ]]; then
  if aws iam get-instance-profile --instance-profile-name myS3Role >/dev/null 2>&1; then
    LAB_INSTANCE_PROFILE_NAME="myS3Role"
  else
    LAB_INSTANCE_PROFILE_NAME="LabInstanceProfile"
  fi
fi
echo "    Lambda Role        : ${LAB_ROLE_ARN}"
echo "    EC2 InstanceProfile: ${LAB_INSTANCE_PROFILE_NAME}"

if [[ -f "${SECRETS_FILE}" ]]; then
  # shellcheck disable=SC1090
  source "${SECRETS_FILE}"
fi

gen_secret() {
  python3 -c "import secrets; print(secrets.token_hex($1))"
}

DB_PASSWORD="${DB_PASSWORD:-$(gen_secret 12)}"
JWT_SECRET="${JWT_SECRET:-$(gen_secret 24)}"
ORIGIN_VERIFY_SECRET="${ORIGIN_VERIFY_SECRET:-$(gen_secret 16)}"

cat >"${SECRETS_FILE}" <<EOF
DB_PASSWORD='${DB_PASSWORD}'
JWT_SECRET='${JWT_SECRET}'
ORIGIN_VERIFY_SECRET='${ORIGIN_VERIFY_SECRET}'
EOF
chmod 600 "${SECRETS_FILE}"

echo "==> [2/6] Deploying network stack (${NETWORK_STACK}, env=${ENV_MODE})..."
aws cloudformation deploy \
  --region "${REGION}" \
  --stack-name "${NETWORK_STACK}" \
  --template-file "${ROOT_DIR}/infra/01-network.yaml" \
  --parameter-overrides \
    ProjectName="${PROJECT_NAME}" \
    Environment="${ENV_MODE}"

ASSETS_BUCKET="$(aws cloudformation describe-stacks \
  --region "${REGION}" \
  --stack-name "${NETWORK_STACK}" \
  --query "Stacks[0].Outputs[?OutputKey=='AssetsBucketName'].OutputValue" \
  --output text)"

echo "==> [3/6] Packaging backend.zip (with offline Linux wheels), lambda.zip, and lambda-js.zip..."
BUILD_DIR="${ROOT_DIR}/build"
rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}/backend_pkg/frontend" "${BUILD_DIR}/backend_pkg/wheels" "${BUILD_DIR}/lambda_pkg" "${BUILD_DIR}/lambda_js_pkg"

cp -r "${ROOT_DIR}/backend" "${ROOT_DIR}/judge" "${ROOT_DIR}/judge_js" "${BUILD_DIR}/backend_pkg/"
cp "${ROOT_DIR}/frontend/index.html" "${BUILD_DIR}/backend_pkg/frontend/"
python3 -m pip download -q \
  --platform manylinux2014_x86_64 --implementation cp --python-version 3.11 --only-binary=:all: \
  -r "${ROOT_DIR}/backend/requirements.txt" -d "${BUILD_DIR}/backend_pkg/wheels" 2>/dev/null || true
(cd "${BUILD_DIR}/backend_pkg" && zip -qr "${BUILD_DIR}/backend.zip" backend judge judge_js frontend wheels)

cp "${ROOT_DIR}/judge/handler.py" "${ROOT_DIR}/judge/sandbox.py" "${ROOT_DIR}/judge/soar_handler.py" "${ROOT_DIR}/judge/workflow_handler.py" "${BUILD_DIR}/lambda_pkg/"
if grep -qE '^\s*[^#\s]' "${ROOT_DIR}/judge/requirements.txt"; then
  python3 -m pip install -q --no-cache-dir \
    --platform manylinux2014_x86_64 --implementation cp --python-version 3.11 --only-binary=:all: \
    -r "${ROOT_DIR}/judge/requirements.txt" -t "${BUILD_DIR}/lambda_pkg" 2>/dev/null \
    || python3 -m pip install -q --no-cache-dir -r "${ROOT_DIR}/judge/requirements.txt" -t "${BUILD_DIR}/lambda_pkg"
fi
(cd "${BUILD_DIR}/lambda_pkg" && zip -qr "${BUILD_DIR}/lambda.zip" .)

cp "${ROOT_DIR}/judge_js/handler.js" "${ROOT_DIR}/judge_js/sandbox.js" "${BUILD_DIR}/lambda_js_pkg/"
(cd "${BUILD_DIR}/lambda_js_pkg" && zip -qr "${BUILD_DIR}/lambda-js.zip" .)

echo "==> [4/6] Uploading artifacts and testcases to s3://${ASSETS_BUCKET}..."
aws s3 cp "${BUILD_DIR}/backend.zip" "s3://${ASSETS_BUCKET}/artifacts/backend.zip" --region "${REGION}"
aws s3 cp "${BUILD_DIR}/lambda.zip" "s3://${ASSETS_BUCKET}/artifacts/lambda.zip" --region "${REGION}"
aws s3 cp "${BUILD_DIR}/lambda-js.zip" "s3://${ASSETS_BUCKET}/artifacts/lambda-js.zip" --region "${REGION}"
aws s3 sync "${ROOT_DIR}/testcases" "s3://${ASSETS_BUCKET}/testcases" --region "${REGION}" --exclude "._*" --delete

ARTIFACT_VERSION="$(date +%Y%m%d%H%M%S)"
echo "==> [5/6] Deploying platform stack (${PLATFORM_STACK})..."
aws cloudformation deploy \
  --region "${REGION}" \
  --stack-name "${PLATFORM_STACK}" \
  --template-file "${ROOT_DIR}/infra/02-platform.yaml" \
  --parameter-overrides \
    ProjectName="${PROJECT_NAME}" \
    NetworkStackPrefix="${PROJECT_NAME}" \
    KeyName="${KEY_NAME}" \
    LabRoleArn="${LAB_ROLE_ARN}" \
    LabInstanceProfileName="${LAB_INSTANCE_PROFILE_NAME}" \
    DbPassword="${DB_PASSWORD}" \
    JwtSecret="${JWT_SECRET}" \
    OriginVerifySecret="${ORIGIN_VERIFY_SECRET}" \
    AlertEmail="${ALERT_EMAIL}" \
    ArtifactVersion="${ARTIFACT_VERSION}"

# Ensure existing Lambdas and ASG instances pick up newly uploaded artifacts on re-deploys.
aws lambda update-function-code \
  --region "${REGION}" \
  --function-name "${PROJECT_NAME}-judge" \
  --s3-bucket "${ASSETS_BUCKET}" \
  --s3-key "artifacts/lambda.zip" >/dev/null || true

aws lambda update-function-code \
  --region "${REGION}" \
  --function-name "${PROJECT_NAME}-judge-js" \
  --s3-bucket "${ASSETS_BUCKET}" \
  --s3-key "artifacts/lambda-js.zip" >/dev/null || true

for fn in soar problem-workflow; do
  aws lambda update-function-code \
    --region "${REGION}" \
    --function-name "${PROJECT_NAME}-${fn}" \
    --s3-bucket "${ASSETS_BUCKET}" \
    --s3-key "artifacts/lambda.zip" >/dev/null || true
done

aws autoscaling start-instance-refresh \
  --region "${REGION}" \
  --auto-scaling-group-name "${PROJECT_NAME}-api-asg" \
  --preferences '{"MinHealthyPercentage":50,"InstanceWarmup":60}' >/dev/null 2>&1 || true

get_output() {
  aws cloudformation describe-stacks \
    --region "${REGION}" \
    --stack-name "${PLATFORM_STACK}" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" \
    --output text
}

APP_URL="$(get_output AppHttpsUrl)"
ALB_DIRECT_URL="$(get_output AlbDirectUrl)"
DASHBOARD_NAME="$(get_output DashboardName)"

echo "==> [6/6] Deployment summary"
echo ""
echo "=========================================================="
echo " 배포 완료! (AWS Academy Learner Lab Online Code Judge)"
echo "=========================================================="
echo " API Gateway HTTPS URL: ${APP_URL}"
echo " ALB Direct URL (403) : ${ALB_DIRECT_URL}"
echo " WAF SQLi 403 Test    : curl -i \"${APP_URL}/api/problems?id=1'+OR+'1'='1'\""
echo " SSM Session Manager  : aws ssm start-session --target <instance-id> --region ${REGION}"
echo " CloudWatch Dashboard : https://${REGION}.console.aws.amazon.com/cloudwatch/home?region=${REGION}#dashboards:name=${DASHBOARD_NAME}"
if [[ -n "${ALERT_EMAIL}" ]]; then
  echo " SNS Email Alert      : ${ALERT_EMAIL} (수신함에서 Confirm subscription 클릭 필요)"
fi
echo "=========================================================="

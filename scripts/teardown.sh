#!/usr/bin/env bash
set -euo pipefail

PROJECT_NAME="${PROJECT_NAME:-online-judge}"
REGION="${AWS_REGION:-${AWS_DEFAULT_REGION:-us-east-1}}"
NETWORK_STACK="${PROJECT_NAME}-network"
PLATFORM_STACK="${PROJECT_NAME}-platform"

empty_bucket() {
  local bucket="$1"
  if [[ -z "${bucket}" || "${bucket}" == "None" ]]; then
    return 0
  fi
  echo "==> Emptying S3 bucket (including versions): ${bucket}"
  python3 - "${bucket}" "${REGION}" <<'EOF'
import sys, boto3
bucket_name, region = sys.argv[1], sys.argv[2]
s3 = boto3.client("s3", region_name=region)
try:
    paginator = s3.get_paginator("list_object_versions")
    for page in paginator.paginate(Bucket=bucket_name):
        objs = [
            {"Key": item["Key"], "VersionId": item["VersionId"]}
            for item in page.get("Versions", []) + page.get("DeleteMarkers", [])
        ]
        if objs:
            s3.delete_objects(Bucket=bucket_name, Delete={"Objects": objs})
except s3.exceptions.NoSuchBucket:
    pass
EOF
}

get_output() {
  local stack="$1"
  local key="$2"
  aws cloudformation describe-stacks \
    --region "${REGION}" \
    --stack-name "${stack}" \
    --query "Stacks[0].Outputs[?OutputKey=='${key}'].OutputValue" \
    --output text 2>/dev/null || true
}

LOGS_BUCKET="$(get_output "${PLATFORM_STACK}" LogsBucketName)"
ASSETS_BUCKET="$(get_output "${NETWORK_STACK}" AssetsBucketName)"

empty_bucket "${LOGS_BUCKET}"

echo "==> Deleting platform stack: ${PLATFORM_STACK}"
aws cloudformation delete-stack --region "${REGION}" --stack-name "${PLATFORM_STACK}"
aws cloudformation wait stack-delete-complete --region "${REGION}" --stack-name "${PLATFORM_STACK}"

empty_bucket "${ASSETS_BUCKET}"

echo "==> Deleting network stack: ${NETWORK_STACK}"
aws cloudformation delete-stack --region "${REGION}" --stack-name "${NETWORK_STACK}"
aws cloudformation wait stack-delete-complete --region "${REGION}" --stack-name "${NETWORK_STACK}"

echo "==> Teardown complete."

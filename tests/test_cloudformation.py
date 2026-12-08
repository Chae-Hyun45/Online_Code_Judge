from __future__ import annotations

from pathlib import Path

import yaml

INFRA_DIR = Path(__file__).resolve().parent.parent / "infra"


class CfnLoader(yaml.SafeLoader):
    pass


def _cfn_tag_constructor(loader, tag_suffix, node):
    if isinstance(node, yaml.ScalarNode):
        return {tag_suffix: loader.construct_scalar(node)}
    if isinstance(node, yaml.SequenceNode):
        return {tag_suffix: loader.construct_sequence(node)}
    if isinstance(node, yaml.MappingNode):
        return {tag_suffix: loader.construct_mapping(node)}
    return None


CfnLoader.add_multi_constructor("!", _cfn_tag_constructor)


def _load_cfn(filename: str) -> dict:
    with (INFRA_DIR / filename).open("r", encoding="utf-8") as f:
        return yaml.load(f, Loader=CfnLoader)


def test_network_stack_sandbox_compliance():
    tpl = _load_cfn("01-network.yaml")
    res = tpl["Resources"]

    assert "IsProd" in tpl["Conditions"]
    assert res["NatGateway2"]["Condition"] == "IsProd"

    subnets = [v for v in res.values() if v["Type"] == "AWS::EC2::Subnet"]
    assert len(subnets) == 6

    endpoints = [v for v in res.values() if v["Type"] == "AWS::EC2::VPCEndpoint"]
    assert len(endpoints) == 2

    nacl_entries = [v for v in res.values() if v["Type"] == "AWS::EC2::NetworkAclEntry"]
    assert any(e["Properties"]["Egress"] is True and e["Properties"]["PortRange"]["From"] == 1024 for e in nacl_entries)

    # Zero-SSH posture (SSM Session Manager replaces Bastion) & pruned bloat (no Route53 / ElastiCache SG).
    assert "BastionSecurityGroup" not in res
    assert "CacheSecurityGroup" not in res
    assert "PrivateHostedZone" not in res
    for sg_name in ("AppSecurityGroup", "DbSecurityGroup"):
        for rule in res[sg_name]["Properties"].get("SecurityGroupIngress", []):
            assert rule["FromPort"] != 22

    assert res["AssetsBucket"]["Properties"]["VersioningConfiguration"]["Status"] == "Enabled"
    assert "LambdaSecurityGroup" not in res


def test_platform_stack_sandbox_compliance():
    tpl = _load_cfn("02-platform.yaml")
    res = tpl["Resources"]

    # Learner Lab CLI-verified forbidden prefixes + pruned redundant services.
    forbidden_prefixes = (
        "AWS::IAM::",
        "AWS::CloudFront::",
        "AWS::Cognito::",
        "AWS::XRay::",
        "AWS::ElastiCache::",
        "AWS::Glue::",
        "AWS::Athena::",
        "AWS::CloudTrail::",
        "AWS::StepFunctions::",
        "AWS::Backup::",
        "AWS::Route53::",
    )
    for name, item in res.items():
        assert not item["Type"].startswith(forbidden_prefixes), f"Forbidden or pruned resource: {name} ({item['Type']})"

    assert "BastionHost" not in res
    assert res["WebApiLaunchTemplate"]["Properties"]["LaunchTemplateData"]["BlockDeviceMappings"][0]["Ebs"]["VolumeType"] == "gp2"

    # RDS Single-AZ, gp2, lowercase engine (required by Learner Lab), private, Enhanced Monitoring disabled.
    rds = res["RDSInstance"]["Properties"]
    assert rds["Engine"] == "mysql"
    assert rds["StorageType"] == "gp2"
    assert rds["MultiAZ"] is False
    assert rds["PubliclyAccessible"] is False
    assert rds["MonitoringInterval"] == 0

    # SSM Parameter points directly to RDS endpoint without Route 53 indirection.
    assert res["SsmDbHost"]["Properties"]["Value"] == {"GetAtt": "RDSInstance.Endpoint.Address"}
    assert "SsmRedisHost" not in res

    assert tpl["Parameters"]["LabInstanceProfileName"]["Default"] == "LabInstanceProfile"
    assert len(res["DbSubnetGroup"]["Properties"]["SubnetIds"]) == 2

    # ASG scales 2 -> 6 (under 9 EC2 Learner Lab cap, freeing Bastion's old slot) + Step Scaling + 30s drain.
    asg = res["WebApiAutoScalingGroup"]["Properties"]
    assert int(asg["MinSize"]) == 2
    assert int(asg["MaxSize"]) == 6
    assert int(asg["MaxSize"]) <= 9
    assert res["LatencyStepScalingPolicy"]["Properties"]["PolicyType"] == "StepScaling"
    assert "RequestCountScalingPolicy" not in res
    assert res["HighLatencyScaleOutAlarm"]["Properties"]["Threshold"] == 1.5
    tg_attrs = res["ApiTargetGroup"]["Properties"]["TargetGroupAttributes"]
    assert any(a["Key"] == "deregistration_delay.timeout_seconds" and a["Value"] == "30" for a in tg_attrs)

    # ALB blocks direct access with 403 and only forwards matching X-Origin-Verify from API Gateway.
    assert res["AlbHttpListener"]["Properties"]["DefaultActions"][0]["FixedResponseConfig"]["StatusCode"] == "403"
    assert res["AlbOriginVerifyRule"]["Properties"]["Conditions"][0]["HttpHeaderConfig"]["HttpHeaderName"] == "X-Origin-Verify"

    # AWS WAFv2 (REGIONAL) attached to ALB with 64KB body inspection, 48KB Payload Cap, Forwarded-IP Rate Limit, and /api/run + /api/submit exclusions.
    waf = res["OnlineJudgeWebAcl"]["Properties"]
    assert waf["Scope"] == "REGIONAL"
    assert waf["AssociationConfig"]["RequestBody"]["APPLICATION_LOAD_BALANCER"]["DefaultSizeInspectionLimit"] == "KB_64"
    assert len(waf["Rules"]) == 4
    assert waf["Rules"][0]["Name"] == "BlockOversizedPayload"
    assert waf["Rules"][1]["Statement"]["RateBasedStatement"]["AggregateKeyType"] == "FORWARDED_IP"
    assert waf["Rules"][1]["Statement"]["RateBasedStatement"]["Limit"] == 1500
    assert waf["Rules"][1]["Statement"]["RateBasedStatement"]["EvaluationWindowSec"] == 60
    excluded_paths = {
        s["ByteMatchStatement"]["SearchString"]
        for s in waf["Rules"][2]["Statement"]["ManagedRuleGroupStatement"]["ScopeDownStatement"]["NotStatement"]["Statement"]["OrStatement"]["Statements"]
    }
    assert excluded_paths == {"/api/submit", "/api/run", "/api/admin/problems"}
    assert res["OnlineJudgeWebAclAssociation"]["Type"] == "AWS::WAFv2::WebACLAssociation"

    # API Gateway HTTP API provides managed HTTPS entry + stage throttling.
    assert res["ApiGatewayHttpApi"]["Properties"]["ProtocolType"] == "HTTP"
    assert res["ApiGatewayRootIntegration"]["Properties"]["RequestParameters"]["overwrite:header.X-Origin-Verify"]
    assert res["ApiGatewayStage"]["Properties"]["DefaultRouteSettings"]["ThrottlingBurstLimit"] == 200

    # Secrets Manager holds encrypted DB/JWT/Origin secrets; SSM holds non-secret config.
    assert res["OnlineJudgeSecrets"]["Type"] == "AWS::SecretsManager::Secret"
    assert "SsmDbPassword" not in res
    assert "SsmJwtSecret" not in res

    # S3 Logs Bucket expires audit logs after 30d (no Glacier/Athena contradiction).
    assert "FrontendBucket" not in res
    logs_rules = res["LogsBucket"]["Properties"]["LifecycleConfiguration"]["Rules"]
    assert all(
        t.get("StorageClass") != "GLACIER"
        for rule in logs_rules
        for t in rule.get("Transitions", [])
    )
    assert any(r["Prefix"] == "submissions/" and r["ExpirationInDays"] == 30 for r in logs_rules)

    # DynamoDB TTL + non-VPC Lambdas with 4+4+2 Bulkhead Concurrency under Learner Lab's 10 cap + Direct DDB write.
    ddb = res["SubmissionsTable"]["Properties"]
    assert ddb["TimeToLiveSpecification"]["Enabled"] is True
    assert "VpcConfig" not in res["JudgeLambdaFunction"]["Properties"]
    assert res["JudgeLambdaFunction"]["Properties"]["Environment"]["Variables"]["DDB_TABLE"] == {"Ref": "SubmissionsTable"}
    assert res["JudgeJsLambdaFunction"]["Properties"]["Environment"]["Variables"]["DDB_TABLE"] == {"Ref": "SubmissionsTable"}
    py_cap = res["JudgePythonSqsMapping"]["Properties"]["ScalingConfig"]["MaximumConcurrency"]
    js_cap = res["JudgeJsSqsMapping"]["Properties"]["ScalingConfig"]["MaximumConcurrency"]
    assert py_cap == 4 and js_cap == 4
    assert py_cap + js_cap <= 8  # leaves >=2 interactive slots under 10 regional cap
    assert res["JudgeDlqAlarm"]["Properties"]["Namespace"] == "AWS/SQS"
    assert res["QueueBacklogAgeAlarm"]["Properties"]["MetricName"] == "ApproximateAgeOfOldestMessage"
    assert res["JudgePythonQueue"]["Properties"]["VisibilityTimeout"] == 90
    assert res["JudgeJsQueue"]["Properties"]["VisibilityTimeout"] == 90
    assert res["TimeoutAlarm"]["Properties"]["Threshold"] == 3

    # EC2 UserData installs Python 3.11 (matching cp311 wheels), DLQ_URL, DB_POOL_MAX=8, multi-worker uvicorn, and single-Lambda verification.
    user_data_sub = res["WebApiLaunchTemplate"]["Properties"]["LaunchTemplateData"]["UserData"]["Fn::Base64"]["Sub"][0]
    assert "python3.11 python3.11-pip unzip" in user_data_sub
    assert "/usr/bin/python3.11 -m uvicorn" in user_data_sub
    assert "--find-links=/opt/online-judge/wheels" in user_data_sub
    assert "DLQ_URL=${JudgeDeadLetterQueue}" in user_data_sub
    assert "DB_POOL_MAX=8" in user_data_sub
    assert "PROBLEM_WORKFLOW_FN=${ProblemWorkflowLambdaFunction}" in user_data_sub
    assert "PROBLEM_WORKFLOW_ARN" not in user_data_sub
    assert "--workers 2" in user_data_sub
    assert "DB_PASSWORD=" not in user_data_sub
    assert "JWT_SECRET=" not in user_data_sub


def test_platform_resilience_polyglot_lambda_and_logs_insights():
    res = _load_cfn("02-platform.yaml")["Resources"]

    assert res["JudgeEventInvokeConfig"]["Properties"]["MaximumRetryAttempts"] == 0
    assert res["JudgeJsEventInvokeConfig"]["Properties"]["MaximumRetryAttempts"] == 0
    assert res["LambdaThrottleAlarm"]["Properties"]["MetricName"] == "Throttles"

    js_fn = res["JudgeJsLambdaFunction"]["Properties"]
    assert js_fn["Runtime"] == "nodejs20.x"
    assert "VpcConfig" not in js_fn
    assert res["JudgeJsLogGroup"]["Type"] == "AWS::Logs::LogGroup"
    assert res["JudgeJsErrorAlarm"]["Properties"]["MetricName"] == "Errors"

    # CloudWatch Logs Insights saved queries span both Python and Node.js log groups.
    insights_queries = [v for v in res.values() if v["Type"] == "AWS::Logs::QueryDefinition"]
    assert len(insights_queries) == 3
    for q in insights_queries:
        assert len(q["Properties"]["LogGroupNames"]) == 2

    # EventBridge SOAR + 2-Minute DLQ/Zombie Sweeper + Single-Lambda Verification Run.
    assert res["SecuritySoarLambdaFunction"]["Type"] == "AWS::Lambda::Function"
    soar_env = res["SecuritySoarLambdaFunction"]["Properties"]["Environment"]["Variables"]
    assert soar_env["DLQ_URL"] == {"Ref": "JudgeDeadLetterQueue"}
    assert soar_env["SOAR_BAN_SEC"] == "60"
    assert soar_env["ZOMBIE_TIMEOUT_SEC"] == "60"
    assert res["SecuritySoarEventRule"]["Type"] == "AWS::Events::Rule"
    assert res["ResilienceSweeperScheduleRule"]["Properties"]["ScheduleExpression"] == "rate(2 minutes)"
    assert res["ProblemWorkflowLambdaFunction"]["Type"] == "AWS::Lambda::Function"

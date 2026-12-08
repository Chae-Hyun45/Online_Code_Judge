'use strict';

/**
 * AWS Lambda (nodejs20.x) judge handler: direct DynamoDB verdict persistence, S3 audit archive, and DLQ safety.
 * Uses only Node.js stdlib and runtime built-in @aws-sdk clients.
 */

const path = require('path');
const { evaluateSubmission, runCustomInput } = require('./sandbox');

const MIN_REMAINING_MS = 4000;

let defaultS3 = null;
function getDefaultS3() {
  if (!defaultS3) {
    const { S3Client, GetObjectCommand, PutObjectCommand } = require('@aws-sdk/client-s3');
    const client = new S3Client({});
    defaultS3 = {
      async getText(bucket, key) {
        const resp = await client.send(new GetObjectCommand({ Bucket: bucket, Key: key }));
        return resp.Body.transformToString('utf8');
      },
      async putJson(bucket, key, obj) {
        await client.send(
          new PutObjectCommand({
            Bucket: bucket,
            Key: key,
            Body: Buffer.from(JSON.stringify(obj), 'utf8'),
            ContentType: 'application/json',
          })
        );
      },
    };
  }
  return defaultS3;
}

let defaultDdbClient = null;
function getDefaultDdbUpdater(tableName) {
  if (!tableName) return null;
  return {
    async updateVerdict(submissionId, verdict, judgedAt, meta = {}) {
      if (!defaultDdbClient) {
        const { DynamoDBClient } = require('@aws-sdk/client-dynamodb');
        defaultDdbClient = new DynamoDBClient({});
      }
      const { UpdateItemCommand } = require('@aws-sdk/client-dynamodb');
      const names = { '#st': 'status', '#lang': 'language' };
      const values = {
        ':st': { S: String(verdict.status) },
        ':pc': { N: String(Math.trunc(verdict.passed || 0)) },
        ':tc': { N: String(Math.trunc(verdict.total || 0)) },
        ':mt': { N: String(Math.trunc(verdict.max_time_ms || 0)) },
        ':vd': { S: JSON.stringify(verdict.results || []) },
        ':msg': { S: String(verdict.message || '') },
        ':ja': { S: String(judgedAt) },
        ':rs': { BOOL: false },
        ':lang': { S: String(meta.language || 'javascript') },
      };
      let expr =
        'SET #st = :st, passed_count = :pc, total_count = :tc, max_time_ms = :mt, ' +
        'verdict_detail = :vd, message = :msg, judged_at = :ja, rds_synced = :rs, ' +
        '#lang = if_not_exists(#lang, :lang)';
      if (meta.userId) {
        expr += ', user_id = if_not_exists(user_id, :uid)';
        values[':uid'] = { N: String(Math.trunc(meta.userId)) };
      }
      if (meta.problemId) {
        expr += ', problem_id = if_not_exists(problem_id, :pid)';
        values[':pid'] = { S: String(meta.problemId) };
      }
      await defaultDdbClient.send(
        new UpdateItemCommand({
          TableName: tableName,
          Key: { submission_id: { S: String(submissionId) } },
          UpdateExpression: expr,
          ExpressionAttributeNames: names,
          ExpressionAttributeValues: values,
        })
      );
    },
  };
}

async function persistVerdictToDdb(ddb, submissionId, verdict, judgedAt, meta = {}) {
  if (!ddb || !submissionId || submissionId === 'unknown') return false;
  try {
    await ddb.updateVerdict(submissionId, verdict, judgedAt, meta);
    return true;
  } catch (err) {
    console.warn(`[WARN] Direct DynamoDB verdict update failed (${submissionId}): ${err}`);
    return false;
  }
}

async function loadTestcasesFromKeys(s3, assetsBucket, testcaseKeys) {
  const testcases = [];
  for (const pair of testcaseKeys) {
    if (!Array.isArray(pair) || pair.length !== 2) continue;
    const [inKey, outKey] = pair;
    const input = await s3.getText(assetsBucket, inKey);
    const expected = await s3.getText(assetsBucket, outKey);
    testcases.push({ tc_id: path.parse(inKey).name, input, expected });
  }
  return testcases;
}

async function processJobPayload(s3, job, defaultLogsBucket = '', context = null, ddbOverride = null) {
  if (job.force_failure) {
    throw new Error('관리자 장애 주입(Poison-Pill): 강제 JS 채점기 크래시 시뮬레이션');
  }
  const submissionId = job.submission_id;
  const problemId = job.problem_id;
  const code = job.code;
  const userId = Number(job.user_id || 1);
  const nickname = job.nickname || 'unknown';
  const language = job.language || 'javascript';
  const assetsBucket = job.assets_bucket || '';
  const logsBucket = job.logs_bucket || defaultLogsBucket;
  const resultKey = job.result_key || `results/${submissionId}.json`;
  const testcaseKeys = job.testcase_keys || [];
  const ddb = ddbOverride || getDefaultDdbUpdater(job.ddb_table || process.env.DDB_TABLE || '');

  const remMs =
    context && typeof context.getRemainingTimeInMillis === 'function'
      ? Number(context.getRemainingTimeInMillis())
      : null;

  let verdict;
  if (remMs !== null && Number.isFinite(remMs) && remMs < MIN_REMAINING_MS) {
    verdict = {
      status: 'SYSTEM_ERROR',
      message: '채점 워커 실행 제한 시간이 임박하여 안전 종료되었습니다.',
      passed: 0,
      total: testcaseKeys.length,
      max_time_ms: 0,
      results: [],
    };
  } else {
    const testcases =
      assetsBucket && testcaseKeys.length
        ? await loadTestcasesFromKeys(s3, assetsBucket, testcaseKeys)
        : [];

    verdict = testcases.length
      ? evaluateSubmission(code, testcases, 3.0)
      : {
          status: 'RUNTIME_ERROR',
          message: `문제 ${problemId}의 테스트케이스를 찾을 수 없습니다.`,
          passed: 0,
          total: 0,
          max_time_ms: 0,
          results: [],
        };
  }

  const now = new Date();
  const judgedAt = now.toISOString();
  const yyyy = now.getUTCFullYear();
  const mm = String(now.getUTCMonth() + 1).padStart(2, '0');
  const dd = String(now.getUTCDate()).padStart(2, '0');

  // Structured JSON log consumed by CloudWatch MetricFilters + Logs Insights saved queries.
  console.log(
    JSON.stringify({
      event: 'JUDGE_VERDICT',
      submission_id: submissionId,
      user_id: userId,
      nickname,
      problem_id: problemId,
      language,
      status: verdict.status,
      max_time_ms: Math.trunc(verdict.max_time_ms || 0),
    })
  );

  if (logsBucket) {
    await s3.putJson(logsBucket, `submissions/${yyyy}/${mm}/${dd}/${submissionId}.json`, {
      submission_id: submissionId,
      user_id: userId,
      nickname,
      problem_id: problemId,
      language,
      judged_at: judgedAt,
      verdict,
      code,
    });
  }

  const wroteDdb = await persistVerdictToDdb(ddb, submissionId, verdict, judgedAt, {
    userId,
    problemId,
    language,
  });
  if (!wroteDdb && logsBucket) {
    await s3.putJson(logsBucket, resultKey, {
      submission_id: submissionId,
      user_id: userId,
      nickname,
      problem_id: problemId,
      language,
      judged_at: judgedAt,
      verdict,
    });
  }

  if (verdict.status === 'SECURITY_BLOCKED' && process.env.EVENT_BUS_NAME) {
    try {
      const { EventBridgeClient, PutEventsCommand } = require('@aws-sdk/client-eventbridge');
      const eb = new EventBridgeClient({});
      await eb.send(
        new PutEventsCommand({
          Entries: [
            {
              EventBusName: process.env.EVENT_BUS_NAME,
              Source: 'online-judge.security',
              DetailType: 'SecurityBlockedSubmission',
              Detail: JSON.stringify({
                submission_id: submissionId,
                user_id: userId,
                nickname,
                problem_id: problemId,
                language,
              }),
            },
          ],
        })
      );
    } catch (ebErr) {
      console.warn(`[WARN] EventBridge PutEvents skipped: ${ebErr}`);
    }
  }
}

async function writeFailureResult(s3, bucket, submissionId, err, ddb = null) {
  console.log(
    JSON.stringify({
      event: 'JUDGE_FAILURE',
      language: 'javascript',
      submission_id: submissionId,
      error: String(err && err.message ? err.message : err).slice(0, 500),
    })
  );
  const judgedAt = new Date().toISOString();
  const verdict = {
    status: 'SYSTEM_ERROR',
    message: '채점 서버 내부 오류가 발생했습니다. 잠시 후 다시 제출해 주세요.',
    passed: 0,
    total: 0,
    max_time_ms: 0,
    results: [],
  };
  const wroteDdb = await persistVerdictToDdb(ddb, submissionId, verdict, judgedAt, { language: 'javascript' });
  if (wroteDdb || !bucket) return;
  try {
    await s3.putJson(bucket, `results/${submissionId}.json`, {
      submission_id: submissionId,
      language: 'javascript',
      judged_at: judgedAt,
      verdict,
    });
  } catch (putErr) {
    console.error(`[ERROR] failure result write failed: ${putErr}`);
  }
}

exports.handler = async (event, context = null, s3Client = null, ddbOverride = null) => {
  if (event && event.mode === 'run') {
    return runCustomInput(String(event.code || ''), String(event.custom_input || ''), Number(event.timeout_sec) || 3.0);
  }
  if (event && event.mode === 'evaluate') {
    return evaluateSubmission(
      String(event.code || ''),
      Array.isArray(event.testcases) ? event.testcases : [],
      Number(event.timeout_sec) || 3.0
    );
  }
  // AWS Lambda passes a callback function as the 3rd argument, so only use s3Client when it implements our S3 interface.
  const s3 = s3Client && typeof s3Client.getText === 'function' ? s3Client : getDefaultS3();
  let processed = 0;
  for (const record of (event && event.Records) || []) {
    if (record.eventSource === 'aws:sqs' || typeof record.body === 'string') {
      let jobMeta = {};
      try {
        jobMeta = JSON.parse(record.body || '');
        await processJobPayload(s3, jobMeta, '', context, ddbOverride);
      } catch (err) {
        const receiveCount = Number((record.attributes && record.attributes.ApproximateReceiveCount) || 2);
        if (receiveCount >= 2) {
          const ddb = ddbOverride || getDefaultDdbUpdater(jobMeta.ddb_table || process.env.DDB_TABLE || '');
          await writeFailureResult(
            s3,
            jobMeta.logs_bucket || '',
            jobMeta.submission_id || record.messageId || 'unknown',
            err,
            ddb
          );
        }
        throw err; // SQS retries once, then moves to DLQ -> JudgeDlqAlarm / JudgeJsErrorAlarm
      }
      processed += 1;
      continue;
    }

    const s3Info = record.s3 || {};
    const bucket = (s3Info.bucket && s3Info.bucket.name) || '';
    const rawKey = (s3Info.object && s3Info.object.key) || '';
    const key = decodeURIComponent(rawKey.replace(/\+/g, ' '));
    if (!bucket || !key.startsWith('jobs/') || !key.endsWith('.json')) continue;
    try {
      const raw = await s3.getText(bucket, key);
      await processJobPayload(s3, JSON.parse(raw), bucket, context, ddbOverride);
    } catch (err) {
      const ddb = ddbOverride || getDefaultDdbUpdater(process.env.DDB_TABLE || '');
      await writeFailureResult(s3, bucket, path.parse(key).name, err, ddb);
      throw err; // Keep Lambda Errors metric -> JudgeJsErrorAlarm -> SNS.
    }
    processed += 1;
  }
  return { processed };
};

import base64
import json
import logging
import os
from datetime import datetime, timezone

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

sns = boto3.client("sns")
# Set in Lambda > Configuration > Environment variables.
SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]


def lambda_handler(event, context):
    timestamp = datetime.now(timezone.utc).isoformat()

    try:
        raw_body = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            raw_body = base64.b64decode(raw_body).decode("utf-8")
        body = json.loads(raw_body)

        repo = body.get("repo", "unknown-repo")
        pr_number = body.get("pr_number", "N/A")
        author = body.get("author", "unknown-user")

        audit_msg = (
            f"AUDIT LOG | Timestamp: {timestamp} | Resource: {repo} (PR #{pr_number}) | "
            f"Author: {author} | Action: BLOCKED_PR_MERGE (Hardcoded secret detected)."
        )
        logger.warning(audit_msg)

        # Send instant notification to DevSecOps channel
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=f"Security Alert: Secret Detected in {repo}"[:100],
            Message=audit_msg,
        )

        return {"statusCode": 200, "body": "Violation logged and team alerted."}

    except Exception as e:
        logger.error(f"AUDIT LOG ERROR | Timestamp: {timestamp} | Error: {str(e)}")
        raise

from pathlib import Path
from uuid import uuid4

import boto3
from botocore.config import Config
from dotenv import dotenv_values


ROOT_DIR = Path(__file__).resolve().parents[1]

env = dotenv_values(ROOT_DIR / ".env")

required_variables = [
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "AWS_ENDPOINT_URL_S3",
    "AWS_REGION",
]

for variable in required_variables:
    if not env.get(variable):
        raise RuntimeError(f"Missing variable: {variable}")


client = boto3.client(
    "s3",
    endpoint_url=env["AWS_ENDPOINT_URL_S3"],
    aws_access_key_id=env["AWS_ACCESS_KEY_ID"],
    aws_secret_access_key=env["AWS_SECRET_ACCESS_KEY"],
    region_name=env["AWS_REGION"],
    config=Config(
        signature_version="s3v4",
        s3={"addressing_style": "path"},
        connect_timeout=10,
        read_timeout=20,
        retries={
            "total_max_attempts": 2,
            "mode": "standard",
        },
    ),
)

bucket = "queryintel-reports"

key = f"health-check/{uuid4().hex}.txt"

content = b"QueryIntel AI cloud storage test"

uploaded = False

print("=" * 50)
print("QueryIntel AI - Object Storage Test")
print("=" * 50)

print("Bucket:", bucket)

try:
    client.put_object(
        Bucket=bucket,
        Key=key,
        Body=content,
        ContentType="text/plain",
    )

    uploaded = True

    print("[PASS] File uploaded successfully")

    response = client.get_object(
        Bucket=bucket,
        Key=key,
    )

    with response["Body"] as body:
        downloaded_content = body.read()

    if downloaded_content != content:
        raise RuntimeError("File content mismatch")

    print("[PASS] File downloaded successfully")
    print("[PASS] File integrity verified")

finally:
    if uploaded:
        client.delete_object(
            Bucket=bucket,
            Key=key,
        )

        print("[PASS] Test file deleted")

    client.close()

print("=" * 50)
print("Object Storage test successful.")

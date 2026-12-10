import os
from pathlib import Path

import boto3

from botocore.config import Config
from dotenv import dotenv_values


ROOT_DIR = Path(__file__).resolve().parents[3]

BUCKET_NAME = "queryintel-reports"


def create_storage_client():

    local_env = dotenv_values(ROOT_DIR / ".env")

    def get_value(name):

        value = os.getenv(name) or local_env.get(name)

        if not value:
            raise RuntimeError(
                f"Missing storage configuration: {name}"
            )

        return value

    return boto3.client(
        "s3",
        endpoint_url=get_value("AWS_ENDPOINT_URL_S3"),
        aws_access_key_id=get_value("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=get_value("AWS_SECRET_ACCESS_KEY"),
        region_name=get_value("AWS_REGION"),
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


def store_report(key: str, content: bytes) -> bytes:

    client = create_storage_client()

    try:
        client.put_object(
            Bucket=BUCKET_NAME,
            Key=key,
            Body=content,
            ContentType="text/csv",
        )

        response = client.get_object(
            Bucket=BUCKET_NAME,
            Key=key,
        )

        with response["Body"] as body:
            downloaded = body.read(
                len(content) + 1
            )

        if downloaded != content:
            raise RuntimeError(
                "Stored report integrity check failed"
            )

        return downloaded

    finally:
        client.close()

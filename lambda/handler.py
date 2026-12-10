"""SKELETON (planned): AWS Lambda triggered by an S3 upload event.
Intended to run ingestion asynchronously. Not yet deployed or tested."""


def lambda_handler(event, context):
    records = event.get("Records", [])
    keys = [r["s3"]["object"]["key"] for r in records]
    # TODO: download from S3, extract, chunk, embed, store index
    return {"statusCode": 200, "processed": keys}

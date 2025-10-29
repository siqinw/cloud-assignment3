import boto3
import os

def handler(event, context):
    ddb = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])

    for record in event.get("Records", []):
        event_name = record["eventName"]
        key = record["s3"]["object"]["key"]
        size = record["s3"]["object"].get("size", 0)
        print(f"[SizeTracker] {event_name} on {key}, size={size}")

        ddb.put_item(Item={"timestamp": record["eventTime"], "bucketName": record["s3"]["bucket"]["name"], "objectKey": key, "size": size})


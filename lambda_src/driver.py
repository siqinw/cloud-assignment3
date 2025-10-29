import boto3
import os
import json
import time
import urllib3

def handler(event, context):
    """
    Driver Lambda:
    1. Creates, updates, and deletes S3 objects to trigger the size-tracking lambda.
    2. Waits between operations to generate spaced data points.
    3. Calls the REST API endpoint (plotting lambda) to generate the plot.
    """
    s3 = boto3.client("s3")
    bucket_name = os.environ["BUCKET_NAME"]
    api_url = os.environ.get("PLOT_API_URL")  # You can pass this via env var in CDK

    print(f"[Driver] Starting operations on bucket: {bucket_name}")

    # 1️⃣ Create assignment1.txt
    s3.put_object(Bucket=bucket_name, Key="assignment1.txt", Body="Empty Assignment 1")
    print("[Driver] Created assignment1.txt (19 bytes)")
    time.sleep(1)

    # 2️⃣ Update assignment1.txt
    s3.put_object(Bucket=bucket_name, Key="assignment1.txt", Body="Empty Assignment 2222222222")
    print("[Driver] Updated assignment1.txt (28 bytes)")
    time.sleep(1)

    # 3️⃣ Delete assignment1.txt
    s3.delete_object(Bucket=bucket_name, Key="assignment1.txt")
    print("[Driver] Deleted assignment1.txt")
    time.sleep(1)

    # 4️⃣ Create assignment2.txt
    s3.put_object(Bucket=bucket_name, Key="assignment2.txt", Body="33")
    print("[Driver] Created assignment2.txt (2 bytes)")
    time.sleep(1)

    # 5️⃣ Call plotting API endpoint
    if api_url:
        print(f"[Driver] Calling plotting API at {api_url}")
        http = urllib3.PoolManager()
        response = http.request("GET", api_url + "stats")
        print(f"[Driver] Plotting API response: {response.status}")
    else:
        print("[Driver] Skipping plotting API call (PLOT_API_URL not set).")

    print("[Driver] Completed all operations.")
    return {
        "statusCode": 200,
        "body": json.dumps({"message": "Driver Lambda completed all S3 actions"})
    }

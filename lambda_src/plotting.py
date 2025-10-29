import boto3
import os
import io
import matplotlib.pyplot as plt
from datetime import datetime, timedelta, timezone
from boto3.dynamodb.conditions import Key


def handler(event, context):
    table_name = os.environ["TABLE_NAME"]
    bucket_name = os.environ["BUCKET_NAME"]
    index_name = os.environ.get("INDEX_NAME", "BucketNameIndex")

    ddb = boto3.resource("dynamodb")
    table = ddb.Table(table_name)
    s3 = boto3.client("s3")

    # --- Query the latest size records ---
    resp = table.query(
        IndexName=index_name,
        KeyConditionExpression=Key("bucketName").eq(bucket_name)
    )
    items = resp.get("Items", [])
    if not items:
        print("[Plotting] No data found.")
        return {"statusCode": 200, "body": "No data to plot."}

    def parse_time(ts):
        try:
            return datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except Exception:
            return datetime.utcfromtimestamp(float(ts)).replace(tzinfo=timezone.utc)

    # --- Filter to only 'assignment*' objects to keep plot scale visible ---
    filtered = [i for i in items if i.get("objectKey", "").startswith("assignment")]

    if not filtered:
        print("[Plotting] No assignment* objects found.")
        return {"statusCode": 200, "body": "No assignment objects to plot."}

    items_sorted = sorted(filtered, key=lambda x: x["timestamp"])
    times = [parse_time(i["timestamp"]) for i in items_sorted]
    sizes = [int(i.get("size", 0)) for i in items_sorted]


    now = datetime.now(timezone.utc)
    recent = [(t, s) for t, s in zip(times, sizes)
              if t >= now - timedelta(seconds=10)]

    if not recent:
        print("[Plotting] No recent data (last 10 s).")
        return {"statusCode": 200, "body": "No recent data to plot."}

    t_recent, s_recent = zip(*recent)
    max_size = max(sizes)

    # --- Enhance visualization ---
    plt.figure(figsize=(7, 4))
    plt.plot(t_recent, s_recent, marker='o', linewidth=2, color='royalblue', label='Bucket size (last 10 s)')
    plt.axhline(y=max_size, color='red', linestyle='--', linewidth=1.5, label=f'Max ever: {max_size} bytes')

    # Label each point with size value
    for x, y in zip(t_recent, s_recent):
        plt.text(x, y + (max_size * 0.02 + 1), f"{y}B", ha='center', fontsize=9, color='black')

    plt.title(f"Bucket Size History – {bucket_name}", fontsize=12)
    plt.xlabel("Time (UTC)", fontsize=10)
    plt.ylabel("Size (bytes)", fontsize=10)
    plt.legend()
    plt.grid(alpha=0.3)

    # Auto scale Y to highlight small size changes
    y_max = max(max_size * 1.2, 50)
    plt.ylim(bottom=-5, top=y_max)

    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=120)
    buf.seek(0)
    plt.close()

    s3.put_object(
        Bucket=bucket_name,
        Key="plot",
        Body=buf.getvalue(),
        ContentType="image/png",
    )

    print(f"[Plotting] Uploaded enhanced plot to s3://{bucket_name}/plot")
    return {"statusCode": 200, "body": f"Enhanced plot generated for {bucket_name}"}

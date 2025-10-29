from aws_cdk import (
    Stack,
    Duration,
    aws_lambda as _lambda,
    aws_s3 as s3,
    aws_s3_notifications as s3n,
    RemovalPolicy,
)
from constructs import Construct


class LambdaStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, *, table, **kwargs):
        super().__init__(scope, construct_id, **kwargs)

        bucket = s3.Bucket(
            self,
            "MonitoredBucket",
            auto_delete_objects=True,
            removal_policy=RemovalPolicy.DESTROY,
        )

        # ✅ Reuse Matplotlib layer from Assignment 2
        matplotlib_layer = _lambda.LayerVersion.from_layer_version_arn(
            self,
            "MatplotlibLayer",
            "arn:aws:lambda:us-west-2:944837226096:layer:matplotlib-al2023:1"
        )

        # --- SizeTracking Lambda ---
        self.size_tracking_fn = _lambda.Function(
            self,
            "SizeTrackingLambda",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="size_tracking.handler",
            code=_lambda.Code.from_asset("lambda_src"),
            timeout=Duration.seconds(30),
            environment={"TABLE_NAME": table.table_name},
        )
        table.grant_write_data(self.size_tracking_fn)
        bucket.grant_read(self.size_tracking_fn)
        bucket.add_event_notification(
            s3.EventType.OBJECT_CREATED, s3n.LambdaDestination(self.size_tracking_fn)
        )
        bucket.add_event_notification(
            s3.EventType.OBJECT_REMOVED, s3n.LambdaDestination(self.size_tracking_fn)
        )

        # --- Plotting Lambda (uses the layer) ---
        self.plotting_fn = _lambda.Function(
            self,
            "PlottingLambda",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="plotting.handler",
            code=_lambda.Code.from_asset("lambda_src"),
            timeout=Duration.seconds(60),
            environment={
                "TABLE_NAME": table.table_name,
                "BUCKET_NAME": bucket.bucket_name,
                "INDEX_NAME": "BucketNameIndex",
            },
            layers=[matplotlib_layer],
        )
        table.grant_read_data(self.plotting_fn)
        bucket.grant_read_write(self.plotting_fn)

        # --- Driver Lambda ---
        self.driver_fn = _lambda.Function(
            self,
            "DriverLambda",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="driver.handler",
            code=_lambda.Code.from_asset("lambda_src"),
            timeout=Duration.seconds(60),
            environment={
                "TABLE_NAME": table.table_name,
                "BUCKET_NAME": bucket.bucket_name,
            },
        )
        table.grant_read_write_data(self.driver_fn)
        bucket.grant_read_write(self.driver_fn)

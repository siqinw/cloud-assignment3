from aws_cdk import (
    Stack,
    aws_apigateway as apigw,
    CfnOutput,   # ✅ <-- Add this import
)
from constructs import Construct


class ApiStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, *, handler_lambda, **kwargs):
        super().__init__(scope, construct_id, **kwargs)

        # REST API using the plotting lambda
        api = apigw.LambdaRestApi(
            self,
            "BucketStatsApi",
            handler=handler_lambda,
            proxy=False,
            deploy_options=apigw.StageOptions(stage_name="prod"),
        )

        stats = api.root.add_resource("stats")
        stats.add_method("GET")

        # ✅ Export the API URL so we can use it later
        CfnOutput(
            self,
            "ApiUrlOutput",
            value=api.url,
            export_name="PlottingApiUrl"
        )

        self.api_url = api.url

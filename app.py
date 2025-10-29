#!/usr/bin/env python3
import aws_cdk as cdk
from storage_stack import StorageStack
from lambda_stack import LambdaStack
from api_stack import ApiStack

app = cdk.App()
env = cdk.Environment(account="944837226096", region="us-west-2")

storage = StorageStack(app, "StorageStack", env=env)
lambdas = LambdaStack(app, "LambdaStack", table=storage.table, env=env)
api = ApiStack(app, "ApiStack", handler_lambda=lambdas.plotting_fn, env=env)

# ❌ REMOVE this line (caused cycle)
# lambdas.driver_fn.add_environment("PLOT_API_URL", api.api_url)

app.synth()

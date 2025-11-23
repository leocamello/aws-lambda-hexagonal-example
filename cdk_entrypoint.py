#!/usr/bin/env python3
import os
import aws_cdk as cdk
from cdk.app_stack import HexagonalAppStack

app = cdk.App()
HexagonalAppStack(app, "HexagonalAppStack",
    env=cdk.Environment(account=os.getenv('CDK_DEFAULT_ACCOUNT'), region=os.getenv('CDK_DEFAULT_REGION')),
)

app.synth()

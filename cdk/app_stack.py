from aws_cdk import (
    Stack,
    Duration,
    RemovalPolicy,
    aws_ec2 as ec2,
    aws_rds as rds,
    aws_lambda as lambda_,
    aws_sqs as sqs,
    aws_iam as iam,
    aws_lambda_event_sources as events,
    aws_logs as logs
)
from constructs import Construct

class HexagonalAppStack(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs) -> None:
        super().__init__(scope, id, **kwargs)

        # 1. VPC Definition
        # We need NAT Gateways for the Lambda to reach Bedrock (Public Internet)
        vpc = ec2.Vpc(self, "HexagonalVPC",
            max_azs=2,
            nat_gateways=1,
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="Public",
                    subnet_type=ec2.SubnetType.PUBLIC,
                    cidr_mask=24
                ),
                ec2.SubnetConfiguration(
                    name="Private",
                    subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS,
                    cidr_mask=24
                )
            ]
        )

        # 2. Security Groups
        lambda_sg = ec2.SecurityGroup(self, "LambdaSG", vpc=vpc, description="Allow Lambda Egress")
        rds_sg = ec2.SecurityGroup(self, "RdsSG", vpc=vpc, description="Allow DB Access")
        rds_sg.add_ingress_rule(lambda_sg, ec2.Port.tcp(5432), "Allow Lambda connection")

        # 3. RDS Postgres with RDS Proxy
        # RDS Proxy is essential for Lambda to prevent connection exhaustion
        db_cluster = rds.DatabaseCluster(self, "Database",
            engine=rds.DatabaseClusterEngine.aurora_postgres(
                version=rds.AuroraPostgresEngineVersion.VER_15_6
            ),
            writer=rds.ClusterInstance.serverless_v2("Writer"),
            vpc=vpc,
            security_groups=[rds_sg],
            default_database_name="hexagonal_db",
            removal_policy=RemovalPolicy.DESTROY # For dev/test only
        )

        # Create the Proxy
        proxy = db_cluster.add_proxy("DbProxy",
            secrets=[db_cluster.secret],
            vpc=vpc,
            security_groups=[rds_sg],
            require_tls=True
        )

        # 4. SQS Queue
        dlq = sqs.Queue(self, "DeadLetterQueue")
        queue = sqs.Queue(self, "DocumentQueue",
            visibility_timeout=Duration.seconds(60), # Must be > Lambda timeout
            dead_letter_queue=sqs.DeadLetterQueue(max_receive_count=3, queue=dlq)
        )

        # 5. Lambda Function (Docker Image)
        docker_func = lambda_.DockerImageFunction(self, "HexagonalService",
            code=lambda_.DockerImageCode.from_image_asset("."), # Builds Dockerfile from root
            vpc=vpc,
            security_groups=[lambda_sg],
            timeout=Duration.seconds(30),
            memory_size=1024, # Higher memory = more CPU for faster init
            environment={
                "DATABASE_URL": f"postgresql://{proxy.endpoint}:5432/hexagonal_db", # Point to Proxy
                "DB_SECRET_ARN": db_cluster.secret.secret_arn,
                "SQS_QUEUE_URL": queue.queue_url,
                "AWS_LWA_PASS_THROUGH_PATH": "/events"
            }
        )

        # 6. IAM Permissions
        queue.grant_send_messages(docker_func)
        queue.grant_consume_messages(docker_func)
        db_cluster.secret.grant_read(docker_func) # Lambda needs secret to auth with Proxy

        # Grant Bedrock Permissions
        # Least Privilege: Restrict to specific models
        docker_func.add_to_role_policy(iam.PolicyStatement(
            actions=["bedrock:InvokeModel"],
            resources=[
                "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-v2",
                "arn:aws:bedrock:us-east-1::foundation-model/amazon.titan-text-express-v1"
            ]
        ))

        # 7. SQS Event Source Mapping
        # This triggers the Lambda when messages arrive.
        docker_func.add_event_source(events.SqsEventSource(queue, batch_size=5))

        # 8. Function URL (BFF API Endpoint)
        # We segregate the API to the frontend by exposing this URL
        func_url = docker_func.add_function_url(
            auth_type=lambda_.FunctionUrlAuthType.NONE,
            cors=lambda_.FunctionUrlCorsOptions(
                allowed_origins=["*"],
                allowed_methods=[lambda_.HttpMethod.ALL],
                allowed_headers=["*"]
            )
        )

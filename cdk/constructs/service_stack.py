from aws_cdk import Stack
from constructs import Construct
from cdk.constructs.s3 import S3Construct
from cdk.constructs.dynamodb import DynamoDBConstruct
from cdk.constructs.iam import IamConstruct
from cdk.constructs.lambda_functions import LambdaConstruct
from cdk.constructs.api_gateway import ApiGatewayConstruct
from aws_cdk import Environment

class ServiceStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, env: Environment = None, **kwargs) -> None:
        super().__init__(scope, construct_id, env=env, **kwargs)
        
        # Segregated constructs
        s3_construct = S3Construct(self, "S3Construct")
        input_bucket = next(bucket for name, bucket in s3_construct.buckets.items() if name.startswith("input"))
        output_bucket = next(bucket for name, bucket in s3_construct.buckets.items() if name.startswith("output"))
        ddb_construct = DynamoDBConstruct(self, "DynamoDBConstruct")
        iam_construct = IamConstruct(self, "IamConstruct", 
            input_bucket, output_bucket,
            ddb_construct.jobs)
        lambda_construct = LambdaConstruct(self, "LambdaConstruct", 
            iam_construct.lambda_role, input_bucket,
            output_bucket, ddb_construct.jobs)
        ApiGatewayConstruct(self, "ApiGatewayConstruct", lambda_construct.functions["allrounder"])

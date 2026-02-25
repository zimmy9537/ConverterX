from aws_cdk import App, Stack
from constructs import Construct
from constructs.s3 import S3Construct
from constructs.dynamodb import DynamoDBConstruct
from constructs.iam import IamConstruct
from constructs.lambda_functions import LambdaConstruct
from constructs.api_gateway import ApiGatewayConstruct
from aws_cdk import Environment

class ServiceStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, env: Environment = None, **kwargs) -> None:
        super().__init__(scope, construct_id, env=env, **kwargs)
        
        # Segregated constructs
        s3_construct = S3Construct(self, "S3Construct")
        ddb_construct = DynamoDBConstruct(self, "DynamoDBConstruct")
        iam_construct = IamConstruct(self, "IamConstruct", 
            s3_construct.buckets["input"], s3_construct.buckets["output"], 
            ddb_construct.jobs)
        lambda_construct = LambdaConstruct(self, "LambdaConstruct", 
            iam_construct.lambda_role, s3_construct.buckets["input"], 
            s3_construct.buckets["output"], ddb_construct.jobs)
        api_construct = ApiGatewayConstruct(self, "ApiGatewayConstruct", 
            lambda_construct.functions["upload_handler"])

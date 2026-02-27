from aws_cdk import App, Stack
from constructs import Construct  # This stays (it's the library)
from .s3 import S3Construct      # Changed to .s3
from .dynamodb import DynamoDBConstruct # Changed to .dynamodb
from .iam import IamConstruct           # Changed to .iam
from .lambda_functions import LambdaConstruct # Changed to .lambda_functions
from .api_gateway import ApiGatewayConstruct  # Changed to .api_gateway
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

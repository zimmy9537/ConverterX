from constructs import Construct
from aws_cdk import aws_iam as iam
from aws_cdk.aws_s3 import IBucket
from aws_cdk.aws_dynamodb import ITable

class IamConstruct(Construct):
    def __init__(self, scope: Construct, id: str, input_bucket: IBucket, output_bucket: IBucket, jobs_table: ITable) -> None:
        super().__init__(scope, id)
        self.lambda_role = iam.Role(self, "LambdaRole",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"))
        self.lambda_role.add_managed_policy(iam.ManagedPolicy.from_aws_managed_policy_name("service-role/AWSLambdaBasicExecutionRole"))
        
        # S3 perms
        self.lambda_role.add_to_policy(iam.PolicyStatement(
            actions=["s3:GetObject", "s3:PutObject", "s3:DeleteObject"],
            resources=[input_bucket.bucket_arn, output_bucket.bucket_arn, f"{input_bucket.bucket_arn}/*", f"{output_bucket.bucket_arn}/*"]))
        
        # DDB perms
        self.lambda_role.add_to_policy(iam.PolicyStatement(
            actions=["dynamodb:PutItem", "dynamodb:GetItem", "dynamodb:UpdateItem"],
            resources=[jobs_table.table_arn]))

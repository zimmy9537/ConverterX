import os
from constructs import Construct
from aws_cdk import Duration, aws_lambda as lmb, aws_s3 as s3
from aws_cdk import aws_s3_notifications as s3n
from aws_cdk.aws_iam import IRole
from aws_cdk.aws_s3 import IBucket
from aws_cdk.aws_dynamodb import ITable
from .helper import ConstructHelper

class LambdaConstruct(Construct):
    def __init__(self, scope: Construct, id: str, role: IRole, input_bucket: IBucket, output_bucket: IBucket, jobs_table: ITable) -> None:
        super().__init__(scope, id)
        helper = ConstructHelper()
        cfg = helper.read_config("lambda.json")

        self.libs_layer = self.create_libs_layer()

        self.common_layer = self.create_common_layer()
        
        self.functions = {}
        for fn_cfg in cfg:
            fn = lmb.Function(self, helper.get_resource_name(self, fn_cfg["name"]),
                runtime=lmb.Runtime.PYTHON_3_12,
                handler="lambda_handler.lambda_handler",
                architecture=lmb.Architecture.ARM_64,
                code=lmb.Code.from_asset(f"Service/handlers/lambdas/{fn_cfg['name']}"),
                role=role,
                timeout=Duration.seconds(fn_cfg["timeout"]),
                memory_size=fn_cfg["memory_size"],
                layers=[self.common_layer, self.libs_layer])
            
            # Auto-env
            env_vars = {v: os.environ.get(v, "") for v in fn_cfg.get("environment", [])}
            env_vars.update({
                "INPUT_BUCKET": input_bucket.bucket_name,
                "OUTPUT_BUCKET": output_bucket.bucket_name,
                "JOBS_TABLE": jobs_table.table_name
            })
            for key, value in env_vars.items():
                fn.add_environment(key, value)
            
            self.functions[fn_cfg["name"]] = fn

        # Auto S3 trigger for processor
        input_bucket.add_event_notification(
            s3.EventType.OBJECT_CREATED_PUT,
            s3n.LambdaDestination(self.functions["processor"])
        )

    def create_libs_layer(self):
        return lmb.LayerVersion(self, "LibsLayer",
            compatible_runtimes=[lmb.Runtime.PYTHON_3_12],
            code=lmb.Code.from_asset("Service/handlers/layers/libs")
        )

    def create_common_layer(self):
        return lmb.LayerVersion(self, "CommonCodeLayer",
            compatible_runtimes=[lmb.Runtime.PYTHON_3_12],
            code=lmb.Code.from_asset("Service/handlers/layers/common")
        )

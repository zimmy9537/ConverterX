import os
from constructs import Construct
from aws_cdk import aws_lambda as lmb, aws_s3 as s3
from aws_cdk.aws_iam import IRole
from aws_cdk.aws_s3 import IBucket
from aws_cdk.aws_dynamodb import ITable
from .helper import ConstructHelper
from aws_cdk.aws_lambda import BundlingOptions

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
                handler="handler.main",
                architectures=[lmb.Architecture.ARM_64],
                code=lmb.Code.from_asset(f"lambdas/{fn_cfg['name']}"),
                role=role,
                timeout=lmb.Duration.seconds(fn_cfg["timeout"]),
                memory_size=fn_cfg["memory_size"],
                layers=[self.common_layer, self.libs_layer])
            
            # Auto-env
            env_vars = {v: os.environ.get(v, "") for v in fn_cfg.get("environment", [])}
            env_vars.update({
                "INPUT_BUCKET": input_bucket.bucket_name,
                "OUTPUT_BUCKET": output_bucket.bucket_name,
                "JOBS_TABLE": jobs_table.table_name
            })
            fn.add_environment(**env_vars)
            
            self.functions[fn_cfg["name"]] = fn

        # Auto S3 trigger for processor
        input_bucket.add_event_notification("OBJECT_CREATED_PUT", lmb.Destination(self.functions["processor"]))

def create_libs_layer(self):
    return lmb.LayerVersion(self, "LibsLayer",
        compatible_runtimes=[lmb.Runtime.PYTHON_3_12],
        code=lmb.Code.from_asset("Service/handlers/layers/libs",
            bundling=BundlingOptions(
                image=lmb.Runtime.PYTHON_3_12.bundling_image,
                command=["bash", "-c", "pip install -r requirements.txt -t /asset-output/python"]
            )
        )
    )

def create_common_layer(self):
    return lmb.LayerVersion(self, "CommonCodeLayer",
        compatible_runtimes=[lmb.Runtime.PYTHON_3_12],
        code=lmb.Code.from_asset("Service/handlers/layers/common",
            bundling=BundlingOptions(
                image=lmb.Runtime.PYTHON_3_12.bundling_image,
                command=["bash", "-c", "cp -r python /asset-output/"]  # Copy your db/responses/utils
            )
        )
    )

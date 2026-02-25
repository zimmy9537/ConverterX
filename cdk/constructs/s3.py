from constructs import Construct
from aws_cdk import aws_s3 as s3, RemovalPolicy
from .helper import ConstructHelper

class S3Construct(Construct):
    def __init__(self, scope: Construct, id: str) -> None:
        super().__init__(scope, id)
        helper = ConstructHelper()
        cfg = helper.read_config("s3.json")

        self.buckets = {}
        for b in cfg["buckets"]:
            bucket = s3.Bucket(self, helper.get_resource_name(self, b["name"]),
                bucket_name=helper.get_resource_name(self, b["name"]),
                removal_policy=RemovalPolicy.DESTROY,
                auto_delete_objects=b.get("auto_delete", False),
                block_public_access=s3.BlockPublicAccess.BLOCK_ALL)
            self.buckets[b["name"]] = bucket

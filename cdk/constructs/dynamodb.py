from constructs import Construct
from aws_cdk import aws_dynamodb as ddb, RemovalPolicy,Stack
from .helper import ConstructHelper


class DynamoDBConstruct(Construct):
    def __init__(self, scope: Construct, id: str) -> None:
        super().__init__(scope, id)
        helper = ConstructHelper()
        stack = Stack.of(self)
        for table_cfg in helper.read_config("dynamodb.json"):
            partition_key = ddb.Attribute(name=table_cfg["partition_key"], type=ddb.AttributeType.STRING)
            sort_key = (ddb.Attribute(name=table_cfg["sort_key"], type=ddb.AttributeType.STRING) 
                       if table_cfg.get("sort_key") else None)
            table = ddb.Table(self, helper.get_resource_name(stack , table_cfg["name"]),
                table_name=helper.get_resource_name(stack , table_cfg["name"]),
                partition_key=partition_key, sort_key=sort_key,
                billing_mode=ddb.BillingMode.PAY_PER_REQUEST,
                removal_policy=RemovalPolicy.DESTROY)
            setattr(self, table_cfg["name"], table)

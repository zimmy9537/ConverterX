import json
import os
from aws_cdk import Stack
from constructs import Construct

class ConstructHelper:
    @staticmethod
    def get_resource_name(construct: Construct, name: str):
        stack = Stack.of(construct)
        return f"{name}-{stack.account}-{stack.region}"
    
    @staticmethod
    def read_config(filename: str):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base_dir, "config", filename)
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

import json, os
from constructs import Construct

class ConstructHelper:
    @staticmethod
    def get_resource_name(construct: Construct, name: str):
        return f"{name}-{construct.stack.account}-{construct.stack.region}"
    
    @staticmethod
    def read_config(filename: str):
        path = f"configs/{filename}"
        with open(path, 'r') as f:
            return json.load(f)

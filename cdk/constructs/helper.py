import json, os
from aws_cdk import Stack

class ConstructHelper:
    @staticmethod
    def get_resource_name(stack: Stack, name: str):
        return f"{name}-{stack.account}-{stack.region}"
    
    @staticmethod
    def read_config(filename: str):
        # Use the current working directory as base
        base_dir = os.getcwd()
        path = os.path.join(base_dir, "cdk" , "constructs", "config", filename)
        path = os.path.normpath(path)

        if not os.path.exists(path):
            raise FileNotFoundError(f"Config file not found: {path}")
        
        with open(path, 'r') as f:
            return json.load(f)
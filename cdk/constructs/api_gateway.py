from constructs import Construct
from aws_cdk import aws_apigatewayv2 as apigw, aws_apigatewayv2_integrations as apigw_int
from aws_cdk.aws_lambda import IFunction
from .helper import ConstructHelper

class ApiGatewayConstruct(Construct):
    def _init_(self, scope: Construct, id: str, upload_handler: IFunction) -> None:
        super()._init_(scope, id)
        helper = ConstructHelper()
        api_cfg = helper.read_config("api_resources.json")
        
        # Stable HTTP API
        self.http_api = apigw.HttpApi(self, "HttpApi")
        
        for endpoint, routes in api_cfg["backend_api_endpoints"].items():
            for route in routes:
                # Lambda integration
                integration = apigw_int.LambdaProxyIntegration(
                    handler=upload_handler if route["LAMBDA"] == "upload_handler" else upload_handler
                )
                
                path = f"/{endpoint}"
                if route.get("path_params"):
                    path += "/{" + "/".join(route["path_params"]) + "}"
                
                self.http_api.add_routes(
                    path=path,
                    methods=[apigw.HttpMethod(route["METHOD"])],
                    integration=integration
                )
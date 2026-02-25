"""
Lambda for uploading files to s3
"""

from typing import Any
from response.response_handler import generate_response
from jobs_manager import JobsManager

jobs_manager = JobsManager()

@generate_response
def lambda_handler(event: dict[str, Any], _) -> dict[str, Any]:
    """
    Lambda handler for handling file uploads and job status checks
    Args:
        event (dict): Event data
    Returns:
        dict: Response
    """
    
    queryparam = event["params"]["querystring"]
    method_type = event["context"]["http-method"]

    if method_type == "GET":
        action = queryparam.get("action")
        if action == "get_presigned_post_url":
            file_name = queryparam.get("file_name")
            file_size = queryparam.get("file_size")
            response = jobs_manager.get_presigned_post_url(file_name, file_size)
        elif action == "get_job_status":
            job_id = queryparam.get("job_id")
            response =  jobs_manager.get_job_status(job_id)

    return response

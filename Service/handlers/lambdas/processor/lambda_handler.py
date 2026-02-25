
from typing import Any
from response.response_handler import generate_response
from process_manager import ProcessManager

process_manager = ProcessManager()

@generate_response
def lambda_handler(event: dict[str, Any], _) -> dict[str, Any]:
    """
    Lambda handler for processing jobs
    Args:
        event (dict): Event data
    Returns:
        dict: Response
    """
    process_manager.process_s3_event(event)
    return {"message": "Processing started"}

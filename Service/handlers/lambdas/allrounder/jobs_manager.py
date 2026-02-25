from aws_lambda_powertools import Logger
from exceptions.exceptions import JobsException
from db.generic_repository import GenericRepository
from jobs import JobsStatusResponse, JobsPresignedUrlResponse
from utils.utils import Utils
from db.jobs_model import JobsModel
from presigned_helper import PresignedHelper

import uuid
from http import HTTPStatus

logger = Logger(service="project_manager")
jobs_db = GenericRepository(JobsModel)
presigned_helper = PresignedHelper()

class JobsManager:
    def get_presigned_post_url(file_name: str, file_size: str) -> dict:
        """
        Get presigned post url for uploading files to s3
        Args:
            file_name (str): Name of the file to be uploaded
            file_size (str): Size of the file to be uploaded
        Returns:
            dict: Presigned post url and other details
        """
        try:
            job_id = str(uuid.uuid4())

            presigned_post_url = presigned_helper.generate_presigned_post_url(file_name, job_id)

            job = {
                "job_id": job_id,
                "status": "pending",
                "s3_path": f"{job_id}/{file_name}",
                "file_size": file_size,
                "created_date": Utils.get_current_time()
            }

            jobs_db.create(job)

            val_response = {
                "presigned_post_url": presigned_post_url,
            }
            response = JobsPresignedUrlResponse(**val_response)

            return {
                "statusCode": HTTPStatus.OK.value,
                "message": "Presigned post url generated successfully",
                "data": response.dict()
            }
        except Exception as err:
            logger.error(f"Error while generating presigned post url - {str(err)}")
            raise JobsException("Error while generating presigned post url")

    def get_job_status(job_id: str) -> dict:
        """
        Get job status
        Args:
            job_id (str): Job id
        Returns:
            dict: Job status and other details
        """
        try:
            job = jobs_db.get(job_id)
            if not job:
                raise JobsException("Job not found")

            response = {
                "status": job["status"]
            }

            if job["status"] == "processed":
                presigned_get_url = presigned_helper.generate_presigned_get_url(job["output_s3_path"])
                response["presigned_get_url"] = presigned_get_url

            response = JobsStatusResponse(**response)

            return {
                "statusCode": HTTPStatus.OK.value,
                "message": "Job status fetched successfully",
                "data": response.dict()
                
            }
        except Exception as err:
            logger.error(f"Error while fetching job status - {str(err)}")
            raise JobsException("Error while fetching job status")


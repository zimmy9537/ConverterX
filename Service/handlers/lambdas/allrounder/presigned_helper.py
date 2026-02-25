import boto3
import os

s3_client = boto3.client('s3')
INPUT_BUCKET = os.environ['INPUT_BUCKET']
OUTPUT_BUCKET = os.environ['OUTPUT_BUCKET']

class PresignedHelper:
    def generate_presigned_post_url(file_name: str, job_id: str) -> dict:
        """
        Generate a presigned post url for uploading a file to S3.

        Args:
            file_name (str): The name of the file to be uploaded.
            job_id (str): The job id for which the file is being uploaded.
        Returns:
            dict: A dictionary containing the presigned post url and other details.
        """
        s3_key = f"{job_id}/{file_name}"
        response = s3_client.generate_presigned_post(
            INPUT_BUCKET,
            s3_key,
            Fields={'file_size': '10MB'},  # Optional conditions
            Conditions=[
                ["content-length-range", 0, 10485760]  # 10MB max
            ],
            ExpiresIn=600
        )
        return response

    def generate_presigned_get_url(s3_path: str) -> str:
        """
        Generate a presigned get url for downloading a file from S3.

        Args:
            s3_path (str): The S3 path of the file to be downloaded.
        Returns:
            str: A presigned get url for the specified S3 path.
        """
        response = s3_client.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': OUTPUT_BUCKET,
                'Key': s3_path
            },
            ExpiresIn=3600
        )

        return response

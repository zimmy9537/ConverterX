# process_manager.py (Your JobsManager style)
import os
from aws_lambda_powertools import Logger
from exceptions.exceptions import JobsException
from db.generic_repository import GenericRepository
from utils.utils import Utils
from db.jobs_model import JobsModel
from process_helper import ProcessHelper
from presigned_helper import PresignedHelper
from http import HTTPStatus

logger = Logger(service="statement_processor")
jobs_db = GenericRepository(JobsModel)
process_helper = ProcessHelper()
presigned_helper = PresignedHelper()

class ProcessManager:
    def process_s3_event(self, event: dict) -> None:
        """
        Main orchestrator: S3 event → PDF process → Excel → Status update
        """
        try:
            # Parse S3 event
            record = event['Records'][0]
            bucket_name = record['s3']['bucket']['name']
            s3_key = record['s3']['object']['key']
            job_id = s3_key.split('/')[0]

            logger.info(f"Processing job {job_id}")
            
            # Update status
            job = jobs_db.get_by_id(job_id)
            job["status"] = "processing"
            jobs_db.update(job)
            
            # Process PDF → DataFrame
            df = process_helper.extract_pdf_tables(bucket_name, s3_key)
            rows_extracted = len(df)
            
            if rows_extracted == 0:
                raise JobsException("No data extracted from PDF")
            
            # Generate Excel
            output_key = f"{job_id}/statement.xlsx"
            excel_buffer = process_helper.create_excel_buffer(df)
            
            # Upload Excel
            process_helper.upload_excel(os.environ['OUTPUT_BUCKET'], output_key, excel_buffer)
            
            # Final status update
            job["status"] = "processed"
            jobs_db.update(job)
            
            logger.info(f"Job {job_id} completed: {rows_extracted} rows")
            
        except Exception as err:
            job["status"] = "failed"
            jobs_db.update(job)
            logger.error(f"Job {job_id} failed: {str(err)}")
            raise JobsException(f"Processing failed for {job_id}")

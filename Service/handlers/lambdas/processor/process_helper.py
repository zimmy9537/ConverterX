# process_helper.py (Pure PDF/Excel libs)
import pdfplumber
import pandas as pd
import io
import boto3
from aws_lambda_powertools import Logger
from exceptions.exceptions import JobsException

logger = Logger(service="pdf_processor")
s3_client = boto3.client('s3')

class ProcessHelper:
    @staticmethod
    def extract_pdf_tables(bucket: str, key: str) -> pd.DataFrame:
        """
        Download PDF → Extract tables → Return DataFrame
        """
        logger.info(f"Extracting tables from s3://{bucket}/{key}")
        
        # Download
        pdf_obj = s3_client.get_object(Bucket=bucket, Key=key)
        pdf_bytes = pdf_obj['Body'].read()
        
        # pdfplumber (from layer)
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            tables = []
            for i, page in enumerate(pdf.pages):
                table = page.extract_table()
                if table:
                    logger.info(f"Page {i}: {len(table)} rows")
                    # Header = row 0, data = rest
                    df_page = pd.DataFrame(table[1:], columns=table[0])
                    tables.append(df_page)
        
        if not tables:
            raise JobsException("No tables found")
        
        # Concat all tables
        df = pd.concat(tables, ignore_index=True)
        logger.info(f"Total: {len(df)} rows extracted")
        return df
    
    @staticmethod
    def create_excel_buffer(df: pd.DataFrame) -> io.BytesIO:
        """
        DataFrame → Excel BytesIO buffer
        """
        buffer = io.BytesIO()
        df.to_excel(buffer, index=False, engine='openpyxl')
        buffer.seek(0)
        return buffer
    
    @staticmethod
    def upload_excel(bucket: str, key: str, buffer: io.BytesIO) -> None:
        """
        Upload Excel buffer to S3
        """
        s3_client.put_object(
            Bucket=bucket,
            Key=key,
            Body=buffer,
            ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        logger.info(f"Uploaded: s3://{bucket}/{key}")

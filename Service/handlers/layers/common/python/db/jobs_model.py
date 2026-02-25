from pynamodb.models import Model
from pynamodb.attributes import UnicodeAttribute

# PynamoDB model for Project
class JobsModel(Model):
    class Meta:
        table_name = "jobs"
        region = "ap-south-1"
    job_id = UnicodeAttribute(hash_key=True)
    status = UnicodeAttribute()
    s3_path = UnicodeAttribute()
    output_s3_path = UnicodeAttribute(null=True)
    file_size = UnicodeAttribute()
    created_date = UnicodeAttribute()

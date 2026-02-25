from pydantic import BaseModel

class JobsStatusResponse(BaseModel):
    status: str
    presigned_get_url: str

class JobsPresignedUrlResponse(BaseModel):
    presigned_post_url: dict

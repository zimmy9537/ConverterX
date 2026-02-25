
class ProcessingException(Exception):
    """Custom exception for processing-related errors."""
    pass

class JobsException(ProcessingException):
    """Custom exception for job-related errors."""
    pass

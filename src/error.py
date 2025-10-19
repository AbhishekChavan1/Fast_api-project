from fastapi import HTTPException, status

# Custom exception for duplicate entries
class Duplicate(Exception):
    def __init__(self, msg: str = "Duplicate entry"):
        self.msg = msg
        super().__init__(self.msg)

# Custom exception for not found errors
class NotFound(Exception):
    def __init__(self, msg: str = "Resource not found"):
        self.msg = msg
        super().__init__(self.msg)

# Custom exception for validation errors
class ValidationError(Exception):
    def __init__(self, msg: str = "Validation error"):
        self.msg = msg
        super().__init__(self.msg)

# FastAPI HTTPException wrappers for common errors
def duplicate_exception(detail: str = "Duplicate entry"):
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=detail
    )

def not_found_exception(detail: str = "Resource not found"):
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=detail
    )

def validation_exception(detail: str = "Validation error"):
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail=detail
    )
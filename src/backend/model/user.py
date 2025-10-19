from pydantic import BaseModel, Field
from typing import Optional

class User(BaseModel):
    id: Optional[int] = Field(None, description="The unique identifier for the user")
    username: str = Field(..., description="The username of the user")
    email: Optional[str] = Field(None, description="The email address of the user")
    password: str = Field(..., description="The hashed password of the user")   
    is_active: bool = Field(True, description="Indicates whether the user is active")

from pydantic import BaseModel, Field
from typing import Optional

class Task(BaseModel):
    id: Optional[int] = Field(None, description="Unique identifier for the task")
    title: str = Field(..., description="Title of the task")
    description: Optional[str] = Field(None, description="Detailed description of the task")
    completed: bool = Field(False, description="Status of the task, whether it is completed or not")
    owner_id: int = Field(..., description="Identifier of the user who owns the task")
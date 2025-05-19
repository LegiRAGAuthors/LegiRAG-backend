from pydantic import BaseModel

class TaskUpdate(BaseModel):
    deadline: str
    content: str
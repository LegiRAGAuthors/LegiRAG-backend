from pydantic import BaseModel

class ReminderUpdate(BaseModel):
    case:str
from sqlalchemy.orm import relationship

from app.db import Base
from sqlalchemy import Column, Integer, String, Boolean,ForeignKey,Index,Text

class ReminderTaskModel(Base):
    __tablename__ = "reminder_task"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reminderid=Column(Integer, nullable=False)
    case=Column(Text, nullable=False)
    taskid=Column(Integer, nullable=False)
    content=Column(Text, nullable=False)

    deadline=Column(Text, nullable=True)


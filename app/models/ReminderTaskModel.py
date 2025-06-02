from sqlalchemy.orm import relationship

from app.db import Base
from sqlalchemy import Column, Integer, PrimaryKeyConstraint, String, Boolean,ForeignKey,Index,Text

class ReminderTaskModel(Base):
    __tablename__ = "reminder_task"

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reminderid=Column(Integer, nullable=False)
    case=Column(Text, nullable=False)
    taskid=Column(Integer, nullable=False)
    content=Column(Text, nullable=False)

    deadline=Column(Text, nullable=True)

    __table_args__ = (
        PrimaryKeyConstraint('reminderid', 'taskid','user_id'),
    )


from sqlalchemy.orm import relationship

from app.db import Base
from sqlalchemy import Column, Integer, String, Boolean,ForeignKey,Index,Text,DateTime
from datetime import datetime

class ReminderQAPairModel(Base):
    __tablename__ = "reminder_qa_pairs"

    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("reminderchats.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    reference=Column(Text,nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)#add
    reminderchat = relationship("ReminderChatModel", back_populates="reminder_qa_pairs")
    

    __table_args__ = (
        Index('idx_chat_qa', 'chat_id'),  # 为 chat_id 创建索引
    )
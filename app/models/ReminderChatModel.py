from app.db import Base
from sqlalchemy import Column, Integer, String, Boolean,ForeignKey,Index,DateTime
from datetime import datetime
from sqlalchemy.orm import relationship

class ReminderChatModel(Base):
    __tablename__ = "reminderchats"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    description = Column(String(255), default="New Chat")  # 新增字段，默认值为 "New Chat"
    user = relationship("UserModel", back_populates="reminderchats")
    # 一对多，实现级联删除
    reminder_qa_pairs = relationship("ReminderQAPairModel", back_populates="reminderchat",cascade="all,delete-orphan")

    __table_args__ = (
        Index('idx_user_chat', 'user_id', 'created_at'),  # 创建复合索引，提高查询效率
    )

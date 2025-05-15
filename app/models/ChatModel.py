# Chat Model
from sqlalchemy.orm import relationship

from app.db import Base
from sqlalchemy import Column, Integer, String, Boolean,ForeignKey,Index,DateTime
from datetime import datetime

class ChatModel(Base):
    __tablename__ = "chats"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    description = Column(String(255), default="New Chat")  # 新增字段，默认值为 "New Chat"
    user = relationship("UserModel", back_populates="chats")
    # 一对多，实现级联删除
    qa_pairs = relationship("QAPairModel", back_populates="chat",cascade="all,delete-orphan")

    __table_args__ = (
        Index('idx_user_chat', 'user_id', 'created_at'),  # 创建复合索引，提高查询效率
    )

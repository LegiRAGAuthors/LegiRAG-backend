from app.db import Base
from sqlalchemy import Column, Integer, String, Boolean,ForeignKey,Index,DateTime
from datetime import datetime
from sqlalchemy.orm import relationship

class SuggestChatModel(Base):
    __tablename__ = "suggest_chat"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type_id= Column(Integer, ForeignKey("suggest_report_type.typeid"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    description = Column(String(255), default="New Chat")  
    user = relationship("UserModel", back_populates="suggestchat")
    suggest_qa_pairs = relationship("SuggestQAPairModel", back_populates="suggestchat")

    __table_args__ = (
        Index('idx_user_chat', 'user_id', 'created_at'),  
    )
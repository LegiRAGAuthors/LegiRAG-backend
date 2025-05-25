from sqlalchemy.orm import relationship
from app.db import Base
from sqlalchemy import Column, Integer, String, Boolean,ForeignKey,Index,Text,DateTime
from datetime import datetime

class SuggestQAPairModel(Base):
    __tablename__ = "suggest_qa_pairs"

    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("suggest_chat.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    reference=Column(Text,nullable=True)
    #加createtime 按照时间排序
    created_at = Column(DateTime, default=datetime.utcnow)
    suggestchat = relationship("SuggestChatModel", back_populates="suggest_qa_pairs")
    

    __table_args__ = (
        Index('idx_chat_qa', 'chat_id'),  # 为 chat_id 创建索引
    )
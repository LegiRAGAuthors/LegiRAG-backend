# Chat Model
from sqlalchemy.orm import relationship

from app.db import Base
from sqlalchemy import Column, Integer, String, Boolean,ForeignKey,Index,Text



# QA Pair Model
class QAPairModel(Base):
    __tablename__ = "qa_pairs"

    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("chats.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    reference=Column(Text,nullable=True)
    
    chat = relationship("ChatModel", back_populates="qa_pairs")

    __table_args__ = (
        Index('idx_chat_qa', 'chat_id'),  # 为 chat_id 创建索引
    )
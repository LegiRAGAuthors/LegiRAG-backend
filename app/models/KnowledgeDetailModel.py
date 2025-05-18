from app.db import Base
from sqlalchemy import Column, Integer, Text , ForeignKey, String

class KonwledgeDetailModel(Base):
    __tablename__ = "knowledge_detail_model"
    id = Column(Integer, primary_key=True, index=True)
    typeid = Column(Integer, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255),nullable=False)
    content= Column(Text, nullable=False)
    type=Column(Integer, nullable=False)
from app.db import Base
from sqlalchemy import Column, Integer, Text , ForeignKey, String

class KonwledgeModel(Base):
    __tablename__ = "knowledge_model"

    typeid = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    konwledgeName = Column(String(255),nullable=False)
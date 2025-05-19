from app.db import Base
from sqlalchemy import Column, Integer, Text , ForeignKey, String

class SuggestReportModel(Base):
    __tablename__ = "suggest_report"

    reportid = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name= Column(String(255), nullable=False)
    content= Column(Text, nullable=False)
    createtime=Column(String(255),nullable=False)
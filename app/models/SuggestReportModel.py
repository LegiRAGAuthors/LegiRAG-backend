from app.db import Base
from sqlalchemy import Column, Integer, Text , ForeignKey, String,DateTime
from datetime import datetime

class SuggestReportModel(Base):
    __tablename__ = "suggest_report"

    reportid = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name= Column(String(255), nullable=False)
    typeid= Column(Integer, ForeignKey("suggest_report_type.typeid"), nullable=False)
    content= Column(Text, nullable=False)
    createtime=Column(DateTime, default=datetime.utcnow)
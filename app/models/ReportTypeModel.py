from app.db import Base
from sqlalchemy import Column, Integer, Text , ForeignKey, String

class ReportTypeModel(Base):
    __tablename__ = "suggest_report_type"

    typeid = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    description = Column(String(255),nullable=False)
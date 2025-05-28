from sqlalchemy import Column, Integer, String, Boolean,Text
from sqlalchemy.orm import relationship
from app.db import Base


class TemplateModel(Base):
    __tablename__ = "document_templates"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), unique=True, nullable=False)
    content_text = Column(Text, nullable=False)

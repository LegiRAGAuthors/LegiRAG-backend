from app.db import Base
from sqlalchemy import Column, Integer, Text , ForeignKey, String

class SuggestQuestionModel(Base):
    __tablename__ = "suggest_question"

    id= Column(Integer, primary_key=True, index=True,autoincrement=True)
    questionid= Column(Integer, nullable=False)
    typeid= Column(Integer, ForeignKey("suggest_report_type.typeid"), nullable=False)
    question= Column(Text, nullable=False)
    num_of_option= Column(Integer, nullable=False)
    optionA= Column(Text, nullable=False)
    optionB= Column(Text, nullable=False)
    optionC= Column(Text, nullable=True)
    optionD= Column(Text, nullable=True)
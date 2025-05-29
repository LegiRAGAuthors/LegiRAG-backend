# Pydantic Schema
from typing import List

from pydantic import BaseModel


class QAPairBase(BaseModel):
    question: str
    answer: str


class ChatBase(BaseModel):
    user_id: int


class QAPairResponse(QAPairBase):
    id: int
    chat_id: int

    class Config:
        from_attributes = True

class GeneralQAPairResponse(QAPairBase):
    reportid: int
    reference: str
    type:int #0表示是报告，1表示是聊天记录
    create_at:str



class GeneralResponse(BaseModel):
    id: int
    question:str
    answer:str
    createtime:str
    type:int
    #1:report
    #2:qa
    #3:welcome
    
class ChatResponse(ChatBase):
    id: int
    qa_pairs: List[QAPairResponse]

    class Config:
        from_attributes = True

class ChatDescriptionBase(BaseModel):
    description:str

# 接收前端发送的数据格式
class QuestionOnly(BaseModel):
    question: str


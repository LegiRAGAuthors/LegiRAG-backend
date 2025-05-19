from pydantic import BaseModel
from typing import List

class QuestionItem(BaseModel):
    question: str
    answer: str

class QuestionList(BaseModel):
    items: List[QuestionItem]
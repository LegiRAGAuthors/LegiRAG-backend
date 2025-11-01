import asyncio
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.models import ChatModel, QAPairModel
from zhipuai import ZhipuAI

client = ZhipuAI(api_key="12f35aceb3544d5db6c2aeb1b272ddc7.pUuHhNLhhEow5o4z")
def create_chat(db: Session, db_chat: ChatModel) -> ChatModel:
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat

def create_qa(db: Session, db_pair: QAPairModel) -> QAPairModel:
    db.add(db_pair)
    db.commit()
    db.refresh(db_pair)
    return db_pair
def get_response_stream(db: Session, prompt: str) -> str:
    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[
            {"role": "user", "content": prompt}
        ],
        stream=True
    )
    return response



    

    


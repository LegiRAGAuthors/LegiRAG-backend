from sqlalchemy.orm import Session
from app.models import ChatModel, QAPairModel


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


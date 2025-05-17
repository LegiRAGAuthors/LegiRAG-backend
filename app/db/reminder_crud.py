from sqlalchemy.orm import Session
from app.models import ReminderChatModel,ReminderQAPairModel

def create_reminder_chat(db: Session, db_chat: ReminderChatModel) -> ReminderChatModel:
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat

def create_reminder_qa(db: Session, db_pair: ReminderQAPairModel) -> ReminderQAPairModel:
    db.add(db_pair)
    db.commit()
    db.refresh(db_pair)
    return db_pair
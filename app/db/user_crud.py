# /db/crud.py

from sqlalchemy.orm import Session
from app.models import UserModel


def create_user(db: Session, db_user: UserModel) -> UserModel:
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_username(db: Session, username: str) :
    return db.query(UserModel).filter(UserModel.username == username).first()

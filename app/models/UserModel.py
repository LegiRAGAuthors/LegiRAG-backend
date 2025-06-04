# /db/models.py

from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.db import Base


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, index=True)
    email = Column(String(255), unique=True, index=True)
    hashed_password = Column(String(255))
    disabled = Column(Boolean, default=False)
    typeid = Column(Integer, default=0)  # 0: normal user, 1: admin

    chats = relationship("ChatModel", back_populates="user")
    reminderchats = relationship("ReminderChatModel", back_populates="user")
    suggestchat = relationship("SuggestChatModel", back_populates="user")
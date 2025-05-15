# /db/schemas.py

from pydantic import BaseModel, EmailStr
from typing import Optional


class UserBase(BaseModel):
    username: str
    email: EmailStr


class UserCreate(UserBase):
    password: str


class User(UserBase):
    id: int
    disabled: bool

    class Config:
        from_attributes = True  # 使 Pydantic 模型能够与 SQLAlchemy 模型互操作




#登录注册
# /api/user.py
import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from ..db import SessionLocal, get_user_by_username, create_user
from app.schemas import Token, User, UserCreate,RefreshToken
from app.core import create_access_token, authenticate_user, ACCESS_TOKEN_EXPIRE_MINUTES, get_password_hash, \
    ACCESS_TOKEN_EXPIRE_DAYS, SECRET_KEY, ALGORITHM, verify_refresh_token
from typing import Annotated, Optional
from datetime import datetime, timedelta, timezone
from app.models import UserModel

router = APIRouter()


@router.post("/register")
async def register_user(
        user: UserCreate, db: Session = Depends(SessionLocal)
):
    # 检查用户名是否已存在
    existing_user = get_user_by_username(db, user.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    db_user = UserModel(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password),
    )
    # 创建新用户并保存到数据库
    new_user = create_user(db, db_user)
    return {"username":new_user.username,"message":"User created successfully"}


@router.post("/login")
async def login_for_access_token(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
        db: Session = Depends(SessionLocal)
):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=int(ACCESS_TOKEN_EXPIRE_MINUTES))
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    refresh_token_expires = timedelta(days=int(ACCESS_TOKEN_EXPIRE_DAYS))
    refresh_token = create_access_token(
        data={"sub":user.username},expires_delta=refresh_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": refresh_token,"usertype": user.typeid}
    # return {"access_token": access_token, "token_type": "bearer", "refresh_token": refresh_token}

# 当 Access Token 过期时，客户端可以使用 Refresh Token 获取一个新的 Access Token。
@router.post("/refresh")
async def refresh_access_token(refresh_token: RefreshToken,db:Session = Depends(SessionLocal)) -> Token:
    user = verify_refresh_token(refresh_token.refresh_token,db)
    # Create a new access token
    new_access_token = create_access_token(data={"sub": user.username})
    return Token(access_token = new_access_token,token_type = "bearer")

# 当access token或者refresh token过期时，会返回401，可以查看json中的detail
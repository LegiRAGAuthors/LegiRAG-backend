#法律咨询
import asyncio
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.logger import logger
from fastapi.responses import StreamingResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

#from app.core.rag import get_rag_answer_stream

from app.core.rag import get_rag_answer_stream,get_rag_answer_stream_v2,get_rag_answer_stream_v3,get_rag_answer_stream_v4,get_rag_answer_stream_v5,get_rag_answer_stream_v6
from ..db import SessionLocal, get_user_by_username, create_user,create_chat,create_qa,get_response_stream
from app.schemas import Token, User, UserCreate, UserBase, QAPairBase,ChatDescriptionBase,QuestionOnly
from app.core import create_access_token, authenticate_user, ACCESS_TOKEN_EXPIRE_MINUTES, get_password_hash,get_current_active_user
from typing import Annotated, Optional
from datetime import datetime, timedelta, timezone
from ..models import UserModel, ChatModel, QAPairModel
from app.core import CustomResponse
from ..core.rat import get_rag_answer_stream_v7
router = APIRouter()


# 在登陆后进入进入rags应用后，需要调用这个来展示侧边栏chat列表
@router.get("/me")
async def get_chats(db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    """
    获取当前认证用户的所有聊天记录
    """
    chats = db.query(ChatModel).filter(ChatModel.user_id == current_user.id).all()
    # if not chats:
    #     raise HTTPException(status_code=404, detail="Chats not found")
    return chats[::-1]  if chats else []

# 新建一个chat
@router.post("/new")
async def create_one_chat(user: User = Depends(get_current_active_user), db: Session = Depends(SessionLocal)):
    new_chat = ChatModel(user_id=user.id)
    db_chat = create_chat(db,new_chat)
    return db_chat

# 新建一轮qa
@router.post("/{chat_id}/qa")
async def add_qa_to_chat(chat_id: int, qa: QAPairBase, user: User = Depends(get_current_active_user),db: Session = Depends(SessionLocal),):
    # 查询聊天记录是否存在且属于当前用户
    chat = db.query(ChatModel).filter(ChatModel.id == chat_id, ChatModel.user_id == user.id).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")
        # 如果这是该聊天的第一条 QA，则更新 description
    if len(chat.qa_pairs) == 0:
        description = f"{qa.question}"
        chat.description = (description[:10] + '...') if len(description) > 10 else description
        db.commit()  # 提交更改

    qa_pair = QAPairModel(chat_id=chat.id, question=qa.question, answer=qa.answer)
    new_pair = create_qa(db,qa_pair)
    return new_pair


# 点进某个chat的详情页
@router.get("/{chat_id}/qa")
async def get_qa_pairs(chat_id: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    # 查询聊天记录是否存在且属于当前用户
    chat = db.query(ChatModel).filter(ChatModel.id == chat_id, ChatModel.user_id == current_user.id).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")

    # 获取该聊天记录中的所有问答对
    qa_pairs = db.query(QAPairModel).filter(QAPairModel.chat_id == chat_id).all()

    # return qa_pairs
    return qa_pairs if qa_pairs else []


# 删除某个chat
@router.delete("/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat(chat_id: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    # 查询该聊天记录是否存在且属于当前用户
    chat = db.query(ChatModel).filter(ChatModel.id == chat_id, ChatModel.user_id == current_user.id).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")
    # 删除该聊天记录
    db.delete(chat)
    db.commit()

    return {"detail": "Chat deleted successfully"}

# 更改某个chat的description
@router.patch("/{chat_id}/description")
async def update_chat_description(
        chat_id: int,
        description: ChatDescriptionBase,
        db: Session = Depends(SessionLocal),
        current_user: User = Depends(get_current_active_user)
):
    # 查询聊天记录是否存在且属于当前用户
    chat = db.query(ChatModel).filter(ChatModel.id == chat_id, ChatModel.user_id == current_user.id).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")

    # 更新 description
    chat.description = description.description
    db.commit()
    db.refresh(chat)

    return chat


# 回答问题
@router.post("/{chat_id}/answer/stream")
async def stream_rag_answer(
    chat_id: int,
    body: QuestionOnly,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(SessionLocal)
):
    question = body.question

    # 查询当前聊天
    chat = db.query(ChatModel).filter(ChatModel.id == chat_id, ChatModel.user_id == user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the user")

    if len(chat.qa_pairs) == 0:
        chat.description = (question[:10] + "...") if len(question) > 10 else question
        db.commit()

    # 获取 prompt + 参考文档 + 大模型响应流
    # prompt_str, reference_ids, response_stream, reference_contents = get_rag_answer_stream(question,chat_id,db,user)
    prompt_str, reference_ids, response_stream ,reference_contents= get_rag_answer_stream_v6(question,chat_id,db,user)

    # 内部缓冲区，用于保存完整的答案文本
    full_answer = ""

    async def answer_streamer():
        nonlocal full_answer
        for chunk in response_stream:
            
            content = getattr(chunk.choices[0].delta, "content", "") if hasattr(chunk.choices[0], "delta") else ""
            # content = chunk.choices[0].delta.get("content", "")
            full_answer += content
            yield content
            await asyncio.sleep(0)  # 必须添加让出事件循环

        # 保存 QA 对象到数据库
        qa_pair = QAPairModel(
            chat_id=chat.id,
            question=question,
            answer=full_answer,
            reference=reference_contents
        )
        create_qa(db, qa_pair)

        # 最后输出参考文档
        yield f"\n\n---\n### 参考内容：\n{reference_contents}"

    return StreamingResponse(answer_streamer(), media_type="text/plain")

#生成摘要
@router.get("/{chat_id}/summary")
async def generate_summary(
    chat_id: int,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(SessionLocal)
):
    # 查询当前聊天
    chat = db.query(ChatModel).filter(ChatModel.id == chat_id, ChatModel.user_id == user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the user")

    # 获取聊天记录中的所有问答对
    qa_pairs = db.query(QAPairModel).filter(QAPairModel.chat_id == chat_id).all()

    if not qa_pairs:
        raise HTTPException(status_code=404, detail="No Q&A pairs found for this chat")

    
    q_and_a = " ".join([pair.question + " " + pair.answer for pair in qa_pairs])

       
    prompt=f"请用markdown格式为以下内容生成一个简短的咨询回顾报告：\n{q_and_a}"
    response =  get_response_stream(db,prompt)

    summary = ""
    async def answer_streamer():
        nonlocal summary
        for chunk in response:
            
            content = getattr(chunk.choices[0].delta, "content", "") if hasattr(chunk.choices[0], "delta") else ""
            # content = chunk.choices[0].delta.get("content", "")
            summary += content
            yield content
            await asyncio.sleep(0) 

    filename = f"summary_{chat_id}.md"
    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Content-Type": "text/markdown"
    }

    return StreamingResponse(answer_streamer(), headers=headers, media_type="text/markdown")
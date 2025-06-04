
from fastapi import APIRouter,Depends, status
import asyncio

from sqlalchemy import func
from app.core.Reminder import ReminderUpdate
from app.core.Task import TaskUpdate
from app.schemas import User
from app.core import get_current_active_user
from sqlalchemy.orm import Session
from ..db import SessionLocal
from ..models.ReminderChatModel import ReminderChatModel
from ..db import create_reminder_chat
from app.schemas import QAPairBase,ChatDescriptionBase,QuestionOnly
from fastapi import HTTPException
from ..models.ReminderQAPairModel import ReminderQAPairModel
from ..models.ReminderTaskModel import ReminderTaskModel
from ..db import create_reminder_qa
from app.core.rag import get_rag_answer_stream,get_rag_answer_stream_v4,get_rag_answer_stream_reminder
from fastapi.responses import StreamingResponse
from app.core.reminder_generate import get_reminder_task
from app.core.CustomResponse import CustomResponse
from datetime import datetime


router = APIRouter()

@router.get("/me")
async def get_reminder_chats(db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    """
    获取当前认证用户的所有聊天记录
    """
    chats = db.query(ReminderChatModel).filter(ReminderChatModel.user_id == current_user.id).all()
    # if not chats:
    #     raise HTTPException(status_code=404, detail="Chats not found")
    return chats if chats else []

# 新建一个chat
@router.post("/new")
async def create_one_reminder_chat(user: User = Depends(get_current_active_user), db: Session = Depends(SessionLocal)):
    new_chat = ReminderChatModel(user_id=user.id)
    db_chat = create_reminder_chat(db,new_chat)
    return db_chat

# 新建一轮qa
@router.post("/{chat_id}/qa")
async def add_qa_to_reminder_chat(chat_id: int, qa: QAPairBase, user: User = Depends(get_current_active_user),db: Session = Depends(SessionLocal),):
    # 查询聊天记录是否存在且属于当前用户
    chat = db.query(ReminderChatModel).filter(ReminderChatModel.id == chat_id, ReminderChatModel.user_id == user.id).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")
        # 如果这是该聊天的第一条 QA，则更新 description
    if len(chat.reminder_qa_pairs) == 0:
        description = f"{qa.question}"
        chat.description = (description[:10] + '...') if len(description) > 10 else description
        db.commit()  # 提交更改

    qa_pair = ReminderQAPairModel(chat_id=chat.id, question=qa.question, answer=qa.answer,create_at=datetime.now())
    new_pair = create_reminder_qa(db,qa_pair)
    return new_pair

# 点进某个chat的详情页
@router.get("/{chat_id}/qa")
async def get_reminder_qa_pairs(chat_id: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    # 查询聊天记录是否存在且属于当前用户
    chat = db.query(ReminderChatModel).filter(ReminderChatModel.id == chat_id, ReminderChatModel.user_id == current_user.id).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")

    # 获取该聊天记录中的所有问答对
    qa_pairs = db.query(ReminderQAPairModel).filter(ReminderQAPairModel.chat_id == chat_id).all()

    # return qa_pairs
    return qa_pairs if qa_pairs else []

# 删除某个chat
@router.delete("/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_reminder_chat(chat_id: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    # 查询该聊天记录是否存在且属于当前用户
    chat = db.query(ReminderChatModel).filter(ReminderChatModel.id == chat_id, ReminderChatModel.user_id == current_user.id).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")
    # 删除该聊天记录
    db.delete(chat)
    db.commit()

    return {"detail": "Chat deleted successfully"}
# 更改某个chat的description
@router.patch("/{chat_id}/description")
async def update_reminder_chat_description(
        chat_id: int,
        description: ChatDescriptionBase,
        db: Session = Depends(SessionLocal),
        current_user: User = Depends(get_current_active_user)
):
    # 查询聊天记录是否存在且属于当前用户
    chat = db.query(ReminderChatModel).filter(ReminderChatModel.id == chat_id, ReminderChatModel.user_id == current_user.id).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")

    # 更新 description
    chat.description = description.description
    db.commit()
    db.refresh(chat)

    return chat

# 回答问题
@router.post("/{chat_id}/answer/stream")
async def reminder_stream_rag_answer(
    chat_id: int,
    body: QuestionOnly,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(SessionLocal)
):
    question = body.question

    # 查询当前聊天
    chat = db.query(ReminderChatModel).filter(ReminderChatModel.id == chat_id, ReminderChatModel.user_id == user.id).first()
    if not chat:
        print("Chat not found or does not belong to the user")
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the user")

    if len(chat.reminder_qa_pairs) == 0:
        chat.description = (question[:10] + "...") if len(question) > 10 else question
        db.commit()

    # 获取 prompt + 参考文档 + 大模型响应流
    # 待修改为rag
    prompt_str, reference_ids, response_stream, reference_contents = get_rag_answer_stream_reminder(question,chat_id,db,user)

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
        try:
            qa_pair = ReminderQAPairModel(
                chat_id=chat.id,
                question=question,
                answer=full_answer,
                reference=reference_contents,
                created_at=datetime.now()
            )
            create_reminder_qa(db, qa_pair)
            print("保存QA成功")
        except Exception as e:
           print("保存QA失败：", e)

        # 最后输出参考文档
        # yield full_answer+f"\n\n---\n### 参考内容：\n {reference_contents}"

    return StreamingResponse(answer_streamer(), media_type="text/plain")


#根据用户历史问题生成法律事务日程提醒
@router.post("/{chatid}/newreminder")
async def create_reminder(chatid:int,user:User=Depends(get_current_active_user),  db: Session = Depends(SessionLocal)):
    # 查询聊天记录是否存在且属于当前用户
    chat = db.query(ReminderChatModel).filter(ReminderChatModel.id == chatid, ReminderChatModel.user_id == user.id).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")
    # 获取该聊天记录中的所有问答对
    qa_pairs = db.query(ReminderQAPairModel).filter(ReminderQAPairModel.chat_id == chatid).all()
    if not qa_pairs:
        raise HTTPException(status_code=404, detail="No QAs found for this chat")
    
    #把所有问答对拼起来喂给大模型，生成当前的case是什么样，并给出对应的待办事项清单
    qa_text = "\n".join([f"Q: {qa.question}\nA: {qa.answer}" for qa in qa_pairs])
    
    #让大模型判断case是什么
    prompt = f"请根据以下问答对，回答当前的案情是什么，\n\n{qa_text}"
    
    #调用大模型
    case,tasks=get_reminder_task(prompt)

    max_reminderid = db.query(func.max(ReminderTaskModel.reminderid)).filter(ReminderTaskModel.user_id == user.id).scalar()
    new_reminderid = (max_reminderid or 0) + 1
    
    max_taskid = db.query(func.max(ReminderTaskModel.taskid)).filter(
    ReminderTaskModel.reminderid == new_reminderid,
    ReminderTaskModel.user_id == user.id
   ).scalar()
    next_taskid = (max_taskid or 0) + 1
    result=[]
    for task in tasks:
        #创建待办事项
        
        new_task = ReminderTaskModel(
            reminderid= new_reminderid,
            taskid=next_taskid,
            user_id=user.id,
            case=case,
            content=task['task'],
            deadline=task['deadline']
        )
        db.add(new_task)
        result.append({
            "reminderid":  new_reminderid,
            "taskid": next_taskid,
            "user_id": user.id,
            "case": case,
            "content": task['task'],
            "deadline": task['deadline']
        })
        next_taskid += 1
    db.commit()
    return CustomResponse(
        code=201, message="成功生成", data=result
    )
    # return result
    # return new_reminder

#获取所有的待完成任务
@router.get("/allTasks")
async def get_tasks(db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    """
    获取当前认证用户的所有待完成任务
    """
    tasks = db.query(ReminderTaskModel).filter(ReminderTaskModel.user_id == current_user.id).all()
    # if not chats:
    #     raise HTTPException(status_code=404, detail="Chats not found")
    
    return CustomResponse(
        code=200, message="成功获取", data=tasks
    )
# 获取指定事件的待办项
@router.get("/getreminder/{reminderid}")
async def get_one_reminder(reminderid: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    # 查询聊天记录是否存在且属于当前用户
    tasks = db.query(ReminderTaskModel).filter(ReminderTaskModel.reminderid == reminderid, ReminderTaskModel.user_id == current_user.id).all()

    if not tasks:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")

    
    # return qa_pairs
    return CustomResponse(
        code=200, message="成功获取", data=tasks
    )
#修改指定事件的待办项
@router.patch("/modifytask/{reminderid}/{taskid}")
async def update_one_task(reminderid: int,taskid:int, update: TaskUpdate,db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
     task=db.query(ReminderTaskModel).filter(ReminderTaskModel.reminderid == reminderid, ReminderTaskModel.taskid == taskid, ReminderTaskModel.user_id == current_user.id).first()
     if not task:
            raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user") 
     task.deadline=update.deadline
     task.content=update.content
     db.commit()
     db.refresh(task)
     return {
         "code":200,
         "message":"成功修改"
     }

#删除reminder的接口
@router.delete("/deletereminder/{reminderid}")
async def delete_one_reminder(reminderid: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    # 查询该聊天记录是否存在且属于当前用户
    tasks = db.query(ReminderTaskModel).filter(ReminderTaskModel.reminderid == reminderid, ReminderTaskModel.user_id == current_user.id).all()

    if not tasks:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")
    # 删除该聊天记录
    for task in tasks:
         db.delete(task)
    db.commit()

    return {
        "code":200,
        "message":"成功删除"
    }

#删除task的接口
@router.delete("/deletetask/{reminderid}/{taskid}")
async def delete_one_task(reminderid: int,taskid:int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    # 查询该聊天记录是否存在且属于当前用户
    tasks = db.query(ReminderTaskModel).filter(ReminderTaskModel.reminderid == reminderid, ReminderTaskModel.taskid == taskid, ReminderTaskModel.user_id == current_user.id).all()

    if not tasks:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")
    # 删除该聊天记录
    for task in tasks:
        db.delete(task)
    db.commit()

    return {
        "code":200,
        "message":"成功删除"
    }

#编辑任务的接口
@router.patch("/edit/{reminderid}")
async def update_one_task(reminderid: int,update:ReminderUpdate,db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
     tasks=db.query(ReminderTaskModel).filter(ReminderTaskModel.reminderid == reminderid, ReminderTaskModel.user_id == current_user.id).all()
     if not tasks:
            raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user") 
     for task in tasks:
        task.case=update.case
     db.commit()
     db.refresh(task)
     return {
        "code":201,
        "message":"编辑成功"
    }
 
#获得所有待办的数目
@router.get("/numReminder")
async def get_tasks(db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    """
    获取当前认证用户的所有待完成任务
    """
    num=db.query(func.count(func.distinct(ReminderTaskModel.reminderid))).filter(ReminderTaskModel.user_id== current_user.id).scalar()
    return CustomResponse(
        code=200, message="成功获取", data={"num": num}
    )
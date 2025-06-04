#获取所有的待完成任务
from io import BytesIO, StringIO
import os
from fastapi import APIRouter,Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from ..db import SessionLocal
from app.core import get_current_active_user
from app.schemas import User
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.SuggestReportModel import SuggestReportModel
from ..models.ReportTypeModel import ReportTypeModel
from ..models.SuggestChatModel import SuggestChatModel
from app.core.CustomResponse import CustomResponse
from app.core.Question import QuestionList
from app.db.suggest_report_crud import get_report_content_by_id,text_to_pdf,generate_report_content,addReport
from ..db import create_suggest_chat
from app.models.SuggestQuestionModel import SuggestQuestionModel
from app.models.SuggestQAPairModel import SuggestQAPairModel
from app.schemas import QuestionOnly

from app.core.suggestReport import build_prompt,refactor_llm_answer
from app.core.rag import get_rag_answer_stream,get_rag_answer_stream_suggest

import asyncio
from app.models.QAPairModel import QAPairModel
from ..db import create_qa
from datetime import datetime

router = APIRouter()

#获取所有历史报告
@router.get("/me")
async def get_all_reports(db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
  
    reports = db.query(SuggestReportModel).filter(SuggestReportModel.user_id == current_user.id).all()
    data=[
     {
        "reportid":report.reportid,
        "reportname":report.name,
        "createtime":report.createtime,
    }
    for report in reports
    ]
    return CustomResponse(
        code=200, message="success", data=data
    )

#下载文件接口
@router.get( "/downloadReport/{reportid}")
async def download_report(
    reportid: int,db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)
): 
    filename= f"report_{reportid}.pdf"
    try:
        content= get_report_content_by_id(db, reportid,current_user.id)
        pdf_bytes = text_to_pdf(content)
        output = BytesIO(pdf_bytes)
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
    
#获取所有意见书类型
@router.get("/types")
async def get_all_report_types(db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
  
    types = db.query(ReportTypeModel).all()
    data=[
    {
        "typeid":type.typeid,
        "description":type.description,
    }
    for type in types
    ]
    return CustomResponse(
        code=200, message="success", data=data
    )
# 点进看到某个类型的意见书的聊天记录的历史详情
@router.get("/{typeid}/qa")
async def get_suggest_qa_pairs(typeid: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
    # 查询聊天记录是否存在且属于当前用户
    
    chat = db.query(SuggestChatModel).filter(SuggestChatModel.type_id == typeid, SuggestChatModel.user_id == current_user.id).first()

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")

    # 获取该聊天记录中的所有问答对
    results1 = db.query(
        SuggestQAPairModel.question,
        SuggestQAPairModel.answer,
        SuggestQAPairModel.reference,
        SuggestQAPairModel.created_at).filter(SuggestQAPairModel.chat_id == chat.id).all()
    qa_pairs_part1=[
        {
            "question": result1.question,
            "answer": result1.answer,
            "reference": result1.reference,
            "type": 1,  
            "create_at": result1.created_at,
            "reportid": None
        }
        for result1 in results1
    ]
    results2= db.query(
        SuggestReportModel.reportid,
        SuggestReportModel.createtime,
        SuggestReportModel.name).filter(SuggestReportModel.user_id == current_user.id, SuggestReportModel.typeid == typeid).all()
    qa_pairs_part2=[
        {
            "question": None,
            "answer": result2.name,
            "reference": None,
            "type": 0,
            "create_at": result2.createtime,
            "reportid": result2.reportid
        }
        for result2 in results2
    ]
    all_qa_pairs = qa_pairs_part1 + qa_pairs_part2

    # 按 create_time 排序
    all_qa_pairs_sorted = sorted(all_qa_pairs, key=lambda x:x["create_at"])
   
    # return qa_pairs
    return all_qa_pairs_sorted if all_qa_pairs_sorted else []
#对话
# 回答问题
@router.post("/{typeid}/answer/stream")
async def stream_rag_answer(
    typeid: int,
    body: QuestionOnly,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(SessionLocal)
):
    question = body.question

    # 查询当前聊天
    chat =db.query(SuggestChatModel).filter(SuggestChatModel.user_id == user.id, SuggestChatModel.type_id == typeid).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the user")


    # 获取 prompt + 参考文档 + 大模型响应流
    # prompt_str, reference_ids, response_stream, reference_contents = get_rag_answer_stream(question)
    
    #替换
    prompt_str, reference_ids, response_stream ,reference_contents= get_rag_answer_stream_suggest(question,chat.id,db,user)
    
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
        qa_pair = SuggestQAPairModel(
            chat_id=chat.id,
            question=question,
            answer=full_answer,
            reference=reference_contents,
            created_at=datetime.now()
        )
        db.add(qa_pair)
        db.commit()
        db.refresh(qa_pair)
        print("here")

        # 最后输出参考文档
        # yield full_answer+f"\n\n---\n### 参考内容：\n{reference_contents}"

    return StreamingResponse(answer_streamer(), media_type="text/plain")


#根据类型创建新的聊天
@router.post("/{typeid}/new")
async def create_chat_by_type(
    typeid: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)
):
    try:
        type = db.query(ReportTypeModel).filter(ReportTypeModel.typeid == typeid).first()
        if not type:
            raise HTTPException(status_code=404, detail="type not found")
        #假如该用户已经有该类型的聊天就创建新的聊天，没有就不创建
        chat = db.query(SuggestChatModel).filter(SuggestChatModel.user_id == current_user.id, SuggestChatModel.type_id == typeid).first()
        if  not chat:
            #创建新的聊天
            db_chat=SuggestChatModel(
                user_id=current_user.id,
                type_id=typeid,
                created_at=datetime.now()
            )
            chat = create_suggest_chat(db,db_chat)
        
        #历史记录中增加welcome语句
        welcome_message = f"欢迎使用法律意见书，请在右侧按如实填写您的情况，问题描述越准确，法律意见越全面越精确。咨询过程中我们将严格保障您的隐私安全，涉及到姓名、身份证号等个人信息时，您可以使用化名等代替。"
        qa_pair = SuggestQAPairModel(
            chat_id=chat.id,
            question="",
            answer=welcome_message,
            reference="",
            created_at=datetime.now()
        )
        db.add(qa_pair)
        db.commit()
        db.refresh(qa_pair)


        #处理问题，问题是哪些，先存到数据库中
        questions = db.query(SuggestQuestionModel).filter(SuggestQuestionModel.typeid == typeid).all()
        data = []
        for q in questions:
            options = []
            if q.optionA: options.append({"content": q.optionA})
            if q.optionB: options.append({"content": q.optionB})
            if q.optionC: options.append({"content": q.optionC})
            if q.optionD: options.append({"content": q.optionD})
            data.append({
                "questionrid": q.questionid,
                "question": q.question,
                "options": options
            })

        return CustomResponse(
            code=200, message="成功生成", data=data
        )

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
#提交问卷并生成report
# @router.post("/{typeid}/reportCreate")#reportid
# async def create_report(
#     typeid: int,question:QuestionList, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)
# ):
#     try:
#         #处理question为prompt
#         prompt = ""
#         for item in question.items:
#             prompt += f"问题: {item.question}\n回答: {item.answer}\n"
#         prompt = f"请根据以下问题和回答生成一份报告:\n{prompt}"
#         content=generate_report_content(prompt)
#
#         addReport(db,content,current_user.id,typeid)
#
#     except HTTPException as he:
#         raise he
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
#     return CustomResponse(
#         code=201, message="成功生成", data={"content": content}
#     )

# update：更新生成报告
@router.post("/{typeid}/reportCreate")#reportid
async def create_report(
    typeid: int,question:QuestionList, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)
):
    try:
        targettype = db.query(ReportTypeModel).filter(ReportTypeModel.typeid == typeid).first()
        if not targettype:
            raise HTTPException(status_code=404, detail="type not found")
        #处理question为prompt
        prompt = build_prompt(typeid,question)
        content = generate_report_content(prompt)
        content,cases = refactor_llm_answer(typeid,content,question,db)
        addReport(db,content,current_user.id,typeid,targettype.description)

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
    return CustomResponse(
        code=201, message="成功生成", data={"content": content,"cases":cases}
    )
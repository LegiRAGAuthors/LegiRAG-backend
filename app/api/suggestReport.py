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

#根据类型创建新的聊天
@router.post("/{typeid}/new")
async def create_chat_by_type(
    typeid: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)
):
    try:
        type = db.query(ReportTypeModel).filter(ReportTypeModel.typeid == typeid).first()
        if not type:
            raise HTTPException(status_code=404, detail="type not found")

        new_chat = SuggestChatModel(user_id=current_user.id)
        db_chat = create_suggest_chat(db,new_chat)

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
@router.post("/{chatid}/reportCreate")
async def create_report(
    chatid: int,question:QuestionList, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)
):
    try:
        #处理question为prompt
        prompt = ""
        for item in question.items:
            prompt += f"问题: {item.question}\n回答: {item.answer}\n"
        prompt = f"请根据以下问题和回答生成一份报告:\n{prompt}"
        content=generate_report_content(prompt)

        addReport(db,content,current_user.id)

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
    return CustomResponse(
        code=201, message="成功生成", data={"content": content} 
    )
#获取所有的待完成任务
from io import StringIO
import os
from fastapi import APIRouter,Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from ..db import SessionLocal
from app.core import get_current_active_user
from app.schemas import User
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import SuggestReportModel, ReportTypeModel,SuggestChatModel
from app.core import CustomResponse
from app.db.suggest_report_crud import get_report_path_by_id
from ..db import create_suggest_chat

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
    reportid: int,db: AsyncSession = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)
):
    try:
        path = await get_report_path_by_id(db, id, current_user.id)
        if not path or not os.path.exists(path):
            raise HTTPException(status_code=404, detail="file not found")

        with open(path, newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)

        if not rows:
            raise HTTPException(status_code=500, detail="文件为空")

        headers = rows[0] + ["createtime"]
        rows_data = rows[1:]
        createtime = datetime.datetime.fromtimestamp(os.path.getctime(path)).isoformat()

        output = StringIO()
        writer = pdf.writer(output)
        writer.writerow(["index"] + headers)

        for i, row in enumerate(rows_data, start=1):
            writer.writerow([i] + row + [createtime])

        output.seek(0)
        filename = f"dataset_{id}.pdf"

        return StreamingResponse(
            output,
            media_type="text/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")
    
#获取所有意见书类型
@router.get("/types")
async def get_all_report_types(db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
  
    types = db.query(ReportTypeModel).filter(ReportTypeModel.user_id == current_user.id).all()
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
        type = db.query(ReportTypeModel).filter(ReportTypeModel.typeid == typeid, ReportTypeModel.user_id == current_user.id).first()
        if not type:
            raise HTTPException(status_code=404, detail="type not found")

        new_chat = SuggestChatModel(user_id=current_user.id)
        db_chat = create_suggest_chat(db,new_chat)
        return db_chat

        return CustomResponse(
            code=200, message="success", data={"typeid": type.typeid}
        )

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

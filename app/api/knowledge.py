from fastapi import APIRouter,Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from ..db import SessionLocal
from app.core.CustomResponse import CustomResponse
from app.schemas import User
from app.core import get_current_active_user
from ..models import KonwledgeModel,KnowledgeDetailModel
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()

#查看已有的知识库
@router.get("/me")
async def get_all_reports(db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
  
    results = db.query(KonwledgeModel).filter(KonwledgeModel.user_id == current_user.id).all()
    data=[
    {
        "typeid":result.reportid,
        "knowledgeName":result.konwledgeName,
    }
    for result in results
    ]
    return CustomResponse(
        code=200, message="success", data=data
    )

@router.get("/{typeid}/me")
async def get_qa_pairs(typeid: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
   
    results = db.query(KnowledgeDetailModel).filter(KnowledgeDetailModel.typeid == typeid, KnowledgeDetailModel.user_id == current_user.id).first()

    if not results:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")
    data=[
        {
        "typeid":result.reportid,
        "knowledgeName":result.konwledgeName,
        "content":result.content,
        "type":result.type
    }
    for result in results
    ]
    return CustomResponse(
        code=200, message="success", data=data
    )

#在知识库中新增内容
# @router.post( "/{typeid}/new")
# async def upload_knowledge(
#     file: UploadFile = File(...),  db:  AsyncSession = Depends(SessionLocal),  current_user: User = Depends(get_current_active_user)
# ):
#     try:
#         content = await file.read()
#         # result = await create_prompt_dataset(
#         #     db, content, file.filename, name, description, current_user.id
#         # )
#         return CustomResponse(code=200, message="dataset created", data=result)
#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e))
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")



    
from fastapi import APIRouter,Depends, HTTPException
from sqlalchemy.orm import Session
from ..db import SessionLocal
from app.core import CustomResponse
from app.schemas import User
from app.core import get_current_active_user
from app.models import KonwledgeModel,KnowledgeDetailModel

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
    }
    for result in results
    ]
    return CustomResponse(
        code=200, message="success", data=data
    )
    
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..models import SuggestReportModel
from sqlalchemy.orm import Session
from app.models import ReminderChatModel

async def get_report_path_by_id(
    db: AsyncSession,
    dataset_id: int,
    user_id: int
) -> str:
    stmt = select(SuggestReportModel).where(
        SuggestReportModel.datasetid == dataset_id,
        SuggestReportModel.userid == user_id
    )
    result = await db.execute(stmt)
    report = result.scalar_one_or_none()
    if not report:
        return None
    return report.path

def create_suggest_chat(db: Session, db_chat: ReminderChatModel) -> ReminderChatModel:
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat

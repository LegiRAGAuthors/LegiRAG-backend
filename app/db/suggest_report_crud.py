# from datetime import datetime
# from io import BytesIO
# from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy.future import select
# from ..models import SuggestReportModel
# from ..models.SuggestChatModel import SuggestChatModel
# from ..models.ReportTypeModel import ReportTypeModel
# from sqlalchemy.orm import Session
# from app.models import ReminderChatModel
# from fpdf import FPDF
# from zhipuai import ZhipuAI
# from markdown import markdown
# import pdfkit

# client = ZhipuAI(api_key="12f35aceb3544d5db6c2aeb1b272ddc7.pUuHhNLhhEow5o4z")

# def get_report_content_by_id(
#     db: Session,
#     reportid: int,
#     user_id: int
# ) -> str:
#     report = db.query(SuggestReportModel).filter(
#         SuggestReportModel.reportid == reportid,
#         SuggestReportModel.user_id == user_id
#     ).first()
#     if not report:
#         return None
#     return report.content

# def create_suggest_chat(db: Session, db_chat: SuggestChatModel) -> SuggestChatModel:
#     db.add(db_chat)
#     db.commit()
#     db.refresh(db_chat)
#     return db_chat

# def text_to_pdf(text: str) -> bytes:
#     # pdf = FPDF()
#     # pdf.add_page()
#     # pdf.add_font('SimHei', '', 'app/fonts/SimHei.ttf', uni=True)
#     # pdf.set_font('SimHei', size=12)
#     # for line in text.split('\n'):
#     #     pdf.cell(200, 10, txt=line, ln=1)
#     # pdf_str = pdf.output(dest='S').encode('latin1')

#     # return pdf_str
#     print("zaizheli1")
#     html_body = markdown(text)
#     print("zaizheli2")

#     html_template = f"""
#     <!DOCTYPE html>
#     <html lang="zh-CN">
#     <head>
#         <meta charset="utf-8">
#         <style>
#             body {{
#                 font-family: "Microsoft YaHei", "SimHei", "Arial", sans-serif;
#                 font-size: 14px;
#                 line-height: 1.6;
#             }}
#         </style>
#     </head>
#     <body>
#         {html_body}
#     </body>
#     </html>
#     """
#     print("zaizheli3")

#     pdf_bytes = pdfkit.from_string(html_template, False)
#     print("zaizheli4")

#     return pdf_bytes

# def generate_report_content(prompt:str) -> str:
#     response = client.chat.completions.create(
#         model="glm-4-plus",
#         messages=[
#             {"role": "user", "content": prompt}
#         ]
#     )
#     report=response.choices[0].message.content
#     return report

# def addReport(db: Session, content:str,user_id:int,typeid:int,name_s:str) -> SuggestReportModel:
#     now = datetime.now()
#     formatted_time = now.strftime("%Y-%m-%dT%H:%M:%S")
#     report = SuggestReportModel(
#         name=name_s+"法律意见书报告"+formatted_time,
#         content=content,
#         user_id=user_id,
#         createtime=datetime.now(),
#         typeid=typeid
#     )
#     db.add(report)
#     db.commit()
#     db.refresh(report)
#     return report

# def get_description_by_typeid(db: Session, typeid: int) -> str:
#     report_type = db.query(ReportTypeModel).filter_by(typeid=typeid).first()
#     if report_type is None:
#         return None
#     print("report type:",report_type)
#     return report_type.description

from datetime import datetime, timedelta, timezone
from io import BytesIO
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..models import SuggestReportModel
from ..models.SuggestChatModel import SuggestChatModel
from ..models.ReportTypeModel import ReportTypeModel
from sqlalchemy.orm import Session
from app.models import ReminderChatModel
from fpdf import FPDF
from zhipuai import ZhipuAI
from markdown import markdown
import pdfkit

# 定义北京时间时区（UTC+8）
beijing_tz = timezone(timedelta(hours=8))
client = ZhipuAI(api_key="12f35aceb3544d5db6c2aeb1b272ddc7.pUuHhNLhhEow5o4z")

def get_report_content_by_id(
    db: Session,
    reportid: int,
    user_id: int
) -> str:
    report = db.query(SuggestReportModel).filter(
        SuggestReportModel.reportid == reportid,
        SuggestReportModel.user_id == user_id
    ).first()
    if not report:
        return None
    return report.content

def create_suggest_chat(db: Session, db_chat: SuggestChatModel) -> SuggestChatModel:
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat

def text_to_pdf(text: str) -> bytes:
    # pdf = FPDF()
    # pdf.add_page()
    # pdf.add_font('SimHei', '', 'app/fonts/SimHei.ttf', uni=True)
    # pdf.set_font('SimHei', size=12)
    # for line in text.split('\n'):
    #     pdf.cell(200, 10, txt=line, ln=1)
    # pdf_str = pdf.output(dest='S').encode('latin1')

    # return pdf_str
    print("zaizheli1")
    html_body = markdown(text)
    print("zaizheli2")

    html_template = f"""
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                font-family: "Microsoft YaHei", "SimHei", "Arial", sans-serif;
                font-size: 14px;
                line-height: 1.6;
            }}
        </style>
    </head>
    <body>
        {html_body}
    </body>
    </html>
    """
    print("zaizheli3")

    pdf_bytes = pdfkit.from_string(html_template, False)
    print("zaizheli4")

    return pdf_bytes

def generate_report_content(prompt:str) -> str:
    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    report=response.choices[0].message.content
    return report

def addReport(db: Session, content:str,user_id:int,typeid:int,name_s:str) -> SuggestReportModel:
    now = datetime.now(beijing_tz)
    formatted_time = now.strftime("%Y-%m-%dT%H:%M:%S")
    report = SuggestReportModel(
        name=name_s+"法律意见书报告"+formatted_time,
        content=content,
        user_id=user_id,
        createtime=datetime.now(),
        typeid=typeid
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report

def get_description_by_typeid(db: Session, typeid: int) -> str:
    report_type = db.query(ReportTypeModel).filter_by(typeid=typeid).first()
    if report_type is None:
        return None
    print("report type:",report_type)
    return report_type.description
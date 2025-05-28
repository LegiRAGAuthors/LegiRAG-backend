import os
from docx import Document
from sqlalchemy.orm import Session
from ..models.TemplateModel import TemplateModel
from .session import get_db  # 你需要有一个创建 db session 的方法

def insert_template(db: Session, db_user: TemplateModel) -> TemplateModel:
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_username(db: Session, filename: str) :
    return db.query(TemplateModel).filter(TemplateModel.filename == filename).first()
    

def extract_text_from_docx(file_path):
    doc = Document(file_path)
    return '\n'.join([para.text for para in doc.paragraphs])

def import_templates_to_db():
    dir_path = "D:/Grade3/SoftWare3/codes/iterate3_backend_core/app/data/legal_document_template"

    db: Session = next(get_db())  # 拿到数据库连接

    for filename in os.listdir(dir_path):
        if filename.endswith(".docx"):
            filepath = os.path.join(dir_path, filename)
            content = extract_text_from_docx(filepath)

            # 查重（可选）
            exists = db.query(TemplateModel).filter(TemplateModel.filename == filename).first()
            if exists:
                print(f"模板 {filename} 已存在，跳过。")
                continue

            # 创建模型实例
            template = TemplateModel(
                filename=filename,
                content_text=content
            )

            # 插入数据库
            insert_template(db, template)
            print(f"已成功插入模板：{filename}")

import_templates_to_db()
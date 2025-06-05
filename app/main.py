# 获取当前脚本所在的目录
import os
import sys


current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
sys.path.append(root_dir)


from contextlib import asynccontextmanager
from typing import List
from app.db import SessionLocal,Base,engine,template
from fastapi import FastAPI, Depends
from app.api import user_router,chat_router,reminder_router,suggestReport_router,knowledge_router,upload_router
from fastapi.middleware.cors import CORSMiddleware
from app.db.template import import_templates_to_db
####################################################


# def init_db_question_data():
#     from sqlalchemy import inspect, select
#     from app.models.SuggestQuestionModel import SuggestQuestionModel  # 假设你有这个模型
    
#     db = SessionLocal()
#     try:
#         # 检查 suggest_question 表是否已有数据
#         result = db.query(SuggestQuestionModel).first()
#         if not result:
#             # 插入初始数据
#             questions = [
#         {"id": 1, "questionid": 1, "typeid": 1, "question": "你属于以下哪一方", "num_of_option": 4, "optionA": "行为人", "optionB": "行为人家属", "optionC": "被害人", "optionD": "被害人家属"},
#         {"id": 2, "questionid": 2, "typeid": 1, "question": "该案件是否已经到了执行阶段", "num_of_option": 2, "optionA": "是", "optionB": "否", "optionC": None, "optionD": None},
#         {"id": 3, "questionid": 3, "typeid": 1, "question": "行为人有没有被公安机关采取强制措施", "num_of_option": 2, "optionA": "有", "optionB": "没有", "optionC": None, "optionD": None},
#         {"id": 4, "questionid": 4, "typeid": 1, "question": "行为人实施诈骗行为时处于以下哪个年龄段", "num_of_option": 4, "optionA": "不满14周岁", "optionB": "已满14周岁，未满18周岁", "optionC": "已满十八周岁，不满75周岁", "optionD": "75周岁及以上"},
#         {"id": 5, "questionid": 5, "typeid": 1, "question": "行为人有以下哪些情形", "num_of_option": 4, "optionA": "患有严重疾病，生活不能自理", "optionB": "时怀孕的妇女", "optionC": "是正在哺乳自己孩子的妇女", "optionD": "以上情形都没有"},
#         {"id": 6, "questionid": 6, "typeid": 1, "question": "行为人具有以下哪种情形", "num_of_option": 2, "optionA": "实施电信诈骗", "optionB": "实施一般诈骗", "optionC": None, "optionD": None},
#         {"id": 7, "questionid": 7, "typeid": 1, "question": "行为人是否骗到了财物", "num_of_option": 2, "optionA": "是", "optionB": "否", "optionC": None, "optionD": None},
#         {"id": 8, "questionid": 8, "typeid": 1, "question": "行为人骗取的财物价值是否能确定", "num_of_option": 2, "optionA": "能确定", "optionB": "不能确定", "optionC": None, "optionD": None},
#         {"id": 9, "questionid": 9, "typeid": 1, "question": "行为人骗取的财物价值为多少", "num_of_option": 4, "optionA": "三千元以下", "optionB": "三千元至一万元", "optionC": "一万元至十万元", "optionD": "十万元以上"},
#         {"id": 10, "questionid": 1, "typeid": 2, "question": "你属于以下哪一方", "num_of_option": 4, "optionA": "行为人", "optionB": "行为人家属", "optionC": "被害人", "optionD": "被害人家属"},
#         {"id": 11, "questionid": 2, "typeid": 2, "question": "该案件是否已经到了执行阶段", "num_of_option": 2, "optionA": "是", "optionB": "否", "optionC": None, "optionD": None},
#         {"id": 12, "questionid": 3, "typeid": 2, "question": "行为人有没有被公安机关采取强制措施", "num_of_option": 2, "optionA": "有", "optionB": "没有", "optionC": None, "optionD": None},
#         {"id": 13, "questionid": 4, "typeid": 2, "question": "行为人实施诈骗行为时处于以下哪个年龄段", "num_of_option": 4, "optionA": "不满14周岁", "optionB": "已满14周岁，未满18周岁", "optionC": "已满十八周岁，不满75周岁", "optionD": "75周岁及以上"},
#         {"id": 14, "questionid": 5, "typeid": 2, "question": "实施该行为时，行为人的精神状态属于以下哪种情形", "num_of_option": 4, "optionA": "精神状态正常的人", "optionB": "间歇性精神病人", "optionC": "尚未完全丧失辨认或控制自己行为能力的精神病人", "optionD": "完全丧失辨认和控制自己行为能力的精神病人"},
#         {"id": 15, "questionid": 6, "typeid": 2, "question": "行为人有以下哪些情形", "num_of_option": 4, "optionA": "聋", "optionB": "哑", "optionC": "以上情形都没有", "optionD": "不清楚"},
#         {"id": 16, "questionid": 7, "typeid": 2, "question": "行为人有以下哪些情形", "num_of_option": 4, "optionA": "患有严重疾病，生活不能自理", "optionB": "是正在怀孕的妇女", "optionC": "是正在哺乳自己孩子的妇女", "optionD": "以上情形都没有"},
#         {"id": 17, "questionid": 8, "typeid": 2, "question": "驾驶人在此次事故中负何种责任", "num_of_option": 4, "optionA": "全部责任", "optionB": "主要责任", "optionC": "次要责任", "optionD": "其他"},
#             ]
            
#             for q in questions:
#                 db.add(SuggestQuestionModel(**q))
#             db.commit()
#             print("初始数据已添加")
#         else:
#             print("数据库已有数据，跳过初始化")
#     except Exception as e:
#         db.rollback()
#         print(f"初始化数据失败: {e}")
#     finally:
#         db.close()

# def init_db_suggest_type_data():    
#     from sqlalchemy import inspect, select
#     from app.models.ReportTypeModel import ReportTypeModel  # 假设你有这个模型
    
#     db = SessionLocal()
#     try:
#         # 检查 suggest_question 表是否已有数据
#         result = db.execute(select(ReportTypeModel).limit(1))
#         if not result.scalars().first():
#             # 插入初始数据
#             types = [
#                 {"typeid": 1, "description": "诈骗"},
#                 {"typeid": 2, "description": "交通事故"},
#             ]
            
#             for t in types:
#                 db.add(ReportTypeModel(**t))
#             db.commit()
#             print("初始数据已添加")
#         else:
#             print("数据库已有数据，跳过初始化")
#     except Exception as e:
#         db.rollback()
#         print(f"初始化数据失败: {e}")
#     finally:
#         db.close()
@asynccontextmanager

async def lifespan(app: FastAPI):
    print("启动前执行")
    Base.metadata.create_all(bind=engine)
    import_templates_to_db()
    
    # init_db_question_data()
    # init_db_suggest_type_data()

    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(tables)
    yield
    print("关闭后前执行")

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    #allow_origins=["*"],  # 替换为你的前端地址
    allow_origins=["http://localhost:5173","http://localhost:5174"],  # 调试使用
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],  # 包含 PATCH 和 DELETE
    allow_headers=["*"],
    allow_credentials=True,  # 如果需要 Cookie/Token
)


@app.get("/")
async def root():
    return {"message": "Hello World"}

app.include_router(user_router, prefix="/users", tags=["users"])
app.include_router(chat_router,prefix="/legalConsultation/chats",tags=["chats"])
app.include_router(reminder_router, prefix="/reminder", tags=["reminder"])
app.include_router(suggestReport_router, prefix="/suggestReport", tags=["suggestReport"])
app.include_router(knowledge_router, prefix="/knowledge", tags=["knowledge"])
app.include_router(upload_router,prefix="/upload",tags=["upload"])
# app.include_router(rag_router,prefix="/rag",tags=["rag"])


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
    #uvicorn.run(app,host="10.54.11.157",port=8000)

##########################################################


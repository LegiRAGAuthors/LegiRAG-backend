# 获取当前脚本所在的目录
import os
import sys


current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
sys.path.append(root_dir)


from contextlib import asynccontextmanager
from typing import List
from app.db import SessionLocal,Base,engine
from fastapi import FastAPI, Depends
from app.api import user_router,chat_router,reminder_router
from fastapi.middleware.cors import CORSMiddleware
####################################################
@asynccontextmanager

async def lifespan(app: FastAPI):
    print("启动前执行")
    Base.metadata.create_all(bind=engine)
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(tables)
    yield
    print("关闭后前执行")

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # 替换为你的前端地址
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
# app.include_router(rag_router,prefix="/rag",tags=["rag"])


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app,host="127.0.0.1",port=8000)

##########################################################




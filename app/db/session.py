# /db/session.py
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import Session
import os


load_dotenv()
# 获取环境变量
USER = os.getenv("DB_USER")
HOST = os.getenv("DB_HOST")
PWD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

Base = declarative_base()
SQLALCHEMY_DATABASE_URL = f'mysql+mysqlconnector://{USER}:{PWD}@{HOST}:3306/{DB_NAME}?charset=utf8'
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_size=20,
    max_overflow=50,
    pool_timeout=60,
    pool_pre_ping=True
)
# engine的各个参数需要设置，TODO

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
print(f"读取到的 DB_HOST: {HOST}")
print(f"读取到的 DB_User: {USER}")
print(f"连接数据库：{SQLALCHEMY_DATABASE_URL}")
print("当前工作目录：", os.getcwd())

def get_session_local():
    yield SessionLocal()


Base = declarative_base()


# 获取数据库会话
def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

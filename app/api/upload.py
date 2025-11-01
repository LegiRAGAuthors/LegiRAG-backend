import datetime
import math
import time
from typing import List
import uuid
from fastapi import APIRouter, Query, UploadFile, File,Depends
from fastapi.responses import JSONResponse
from app.core import get_current_active_user
from docx import Document
import os
import shutil
from pydantic import BaseModel
from ..core.show_dir import docx_to_markdown,split_markdown,parse_case,split_markdown_by_title,extract_text_from_docx
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from qdrant_client.models import PointStruct, VectorParams, Distance
from ..db.template import insert_template
from zhipuai import ZhipuAI
from sqlalchemy.orm import Session
from ..models.TemplateModel import TemplateModel
from ..db.session import get_db  # 你需要有一个创建 db session 的方法
from ..db import SessionLocal
from app.schemas import User
from redis import Redis

model =  SentenceTransformer("shibing624/text2vec-base-chinese")
qdrant = QdrantClient(host="10.52.10.255", port=6333,timeout=30.0)
client = ZhipuAI(api_key="12f35aceb3544d5db6c2aeb1b272ddc7.pUuHhNLhhEow5o4z")
r = Redis(host='10.52.10.255', port=6379, decode_responses=True)

router = APIRouter()
UPLOAD_DIR = "temp"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.get("/get_data")
async def get_data(collection_name:str,id):
    result = qdrant.retrieve(
    collection_name=collection_name,
    ids=[id],  # 或 PointId(num=your_id) 如果是数字 ID
    with_payload=True,            # 获取附带 payload
    with_vectors=True             # 获取向量数据
)
    return result


@router.post("/upload_articles/")
async def upload_docx(file: UploadFile = File(...),current_user: User = Depends(get_current_active_user)):
    if not file.filename.endswith(".docx"):
        return JSONResponse(status_code=400, content={"error": "仅支持 .docx 文件"})

    # 保存上传的文件
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # 转换为 markdown + 分段
    markdown_text = docx_to_markdown(file_path)
    blocks = split_markdown(markdown_text, max_chars=500)
    collection_name="law_articles"
    dir_time=time.time()
    r.zadd(collection_name,{file.filename:dir_time})
    # upload_articles(collection_name,qdrant,chunks,file.filename)
    points = []
    for block in blocks:
        timestamp = datetime.datetime.now().isoformat()
        vector = model.encode(block).tolist()
        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "source_file": file.filename,
                    "content": block,
                    "timestamp":timestamp
                }
            )
        )
    if points:  # 如果当前文件解析出的内容不为空才执行 upsert
        qdrant.upsert(
            collection_name=collection_name,
            points=points
        )
    else:
        print(f"Skipped empty file: {file.filename}")

@router.post("/upload_cases/")
async def upload_docx(file: UploadFile = File(...),current_user: User = Depends(get_current_active_user)):
    if not file.filename.endswith(".docx"):
        return JSONResponse(status_code=400, content={"error": "仅支持 .docx 文件"})

    # 保存上传的文件
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # 转换为 markdown + 分段
    markdown_text = docx_to_markdown(file_path)
    # chunks = split_markdown(markdown_text, max_chars=500)
    case=parse_case(markdown_text)
    collection_name="law_cases"
    dir_time=time.time()
    r.zadd(collection_name,{file.filename:dir_time})
    # upload_case(collection_name,qdrant,case=data)
    if case is None:
        return
    vector = model.encode(case['fact'])
    point = PointStruct(
        id=str(uuid.uuid4()),
        vector=vector.tolist(),
        payload=case['payload']
    )
    # logger.info(f"当前文件的案件名为:{case['payload']['案件名']}")
    qdrant.upsert(
        collection_name=collection_name,
        points=[point]
    )

@router.post("/upload_knowledge/")
async def upload_docx(file: UploadFile = File(...),current_user: User = Depends(get_current_active_user)):
    if not file.filename.endswith(".docx"):
        return JSONResponse(status_code=400, content={"error": "仅支持 .docx 文件"})

    # 保存上传的文件
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # 转换为 markdown + 分段
    markdown_text = docx_to_markdown(file_path)
    # chunks = split_markdown(markdown_text, max_chars=500)
    blocks=split_markdown_by_title(markdown_text)
    collection_name="law_knowledge"
    # upload_knowledge(collection_name,qdrant,data,file.filename)
    points=[]
    for block in blocks:
        timestamp=datetime.datetime.now().isoformat()
        vector=model.encode(block["text"]).tolist()
        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "source_file":file.filename,
                    "timestamp":timestamp,
                    "title":block["title"],
                    "content":block["text"],
                }
            )
        )
    dir_time=time.time()
    r.zadd(collection_name,{file.filename:dir_time})
    if points:
        qdrant.upsert(
            collection_name=collection_name,
            points=points
        )
    else:
        print(f"Skipped empty file:{dir}{file.filename}")

from fastapi import APIRouter, Query
from qdrant_client.models import Filter, FieldCondition, MatchValue
from fastapi.responses import JSONResponse

@router.delete("/delete_knowledge_by_file/")
async def delete_knowledge_by_file(
    filename: str = Query(..., description="要删除的文件名，如 '案例.docx'"),
    current_user: User = Depends(get_current_active_user)
):
    collection_name = "law_knowledge"

    # Step 1: 查找所有 source_file == filename 的向量
    hits, _ = qdrant.scroll(
        collection_name=collection_name,
        scroll_filter=Filter(
            must=[
                FieldCondition(
                    key="source_file",
                    match=MatchValue(value=filename)
                )
            ]
        ),
        limit=10000  # 假设最多 1w 条，如果数据更多建议分页 scroll
    )

    if not hits:
        return JSONResponse(status_code=404, content={"message": f"未找到文件 {filename} 的任何向量数据。"})

    ids_to_delete = [pt.id for pt in hits]

    # Step 2: 删除这些向量
    qdrant.delete(
        collection_name=collection_name,
        points_selector={"points": ids_to_delete}
    )

    # Step 3: 删除 Redis 中的记录（如果你使用 r.zadd 存了文件名）
    r.zrem(collection_name, filename)

    return {"message": f"已删除文件 {filename} 的 {len(ids_to_delete)} 条向量数据。"}



class FilesPageResponse(BaseModel):
    total_pages: int  # 总y页数
    page: int
    page_size: int
    files: List[str]

@router.get("/get_dir",response_model=FilesPageResponse)
async def get_files(
    collection_name: str,
    page: int = Query(1, gt=0, description="页码，从1开始"),
    page_size: int = Query(20, gt=0, le=100, description="每页数据量，最大不超过100"),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取对应 collection 下的文件名列表（按时间排序），支持分页
    """
    # 文件名 => 最早的 timestamp
    # file_entries = {}
    # offset = None

    # 每一类 collection 的文件名字段不同
    filename_field_map = {
        "law_cases": "案件名",
        "law_knowledge": "source_file",
        "law_articles": "source_file",
        "law_templates": "filename",
    }

    if collection_name not in filename_field_map:
        return []

    fname_key = filename_field_map[collection_name]

    # # 遍历所有 point，提取文件名和 timestamp
    # while True:
    #     scroll_result, next_page = qdrant.scroll(
    #         collection_name=collection_name,
    #         with_payload=True,
    #         limit=256,
    #         offset=offset
    #     )

    #     for point in scroll_result:
    #         payload = point.payload
    #         if fname_key in payload and 'timestamp' in payload:
    #             fname = payload[fname_key]
    #             ts = payload['timestamp']
    #             if fname not in file_entries or ts < file_entries[fname]:
    #                 file_entries[fname] = ts

    #     if next_page is None:
    #         break
    #     offset = next_page

    # # 根据时间降序排序
    # sorted_files = sorted(file_entries.items(), key=lambda x: x[1], reverse=True)
    # sorted_fnames = [f[0] for f in sorted_files]

    # # # 分页
    # # start = (page - 1) * page_size
    # # end = start + page_size
    # # return sorted_fnames[start:end]
    # total_pages = math.ceil(len(sorted_fnames) / page_size)
    # start = (page - 1) * page_size
    # end = start + page_size
    # page_files = sorted_fnames[start:end]
       # 获取总数
    total = r.zcard(collection_name)
    total_pages = math.ceil(total / page_size)

    # 分页获取
    start = (page - 1) * page_size
    end = start + page_size - 1

    sorted_fnames = r.zrevrange(collection_name, start, end)

    return FilesPageResponse(
        total_pages=total_pages,
        page=page,
        page_size=page_size,
        files=sorted_fnames
    )

    return FilesPageResponse(
        total_pages=total_pages,
        page=page,
        page_size=page_size,
        files=page_files
    )

@router.post("/upload_template/")
async def upload_docx(file: UploadFile = File(...),current_user: User = Depends(get_current_active_user)):
    if not file.filename.endswith(".docx"):
        return JSONResponse(status_code=400, content={"error": "仅支持 .docx 文件"})

    # 保存上传的文件
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    points=[]
    vector=model.encode(file.filename).tolist()
    content=extract_text_from_docx(file_path)
    timestamp=datetime.datetime.now().isoformat()
    points.append(PointStruct(
        id=str(uuid.uuid4()),
        vector=vector,
        payload={
            "filename":file.filename,
            "content":content,
            "timestamp":timestamp,
        }
    )
    )
    collection_name="law_templates"
    dir_time=time.time()
    r.zadd(collection_name,{file.filename:dir_time})
    if points:
        qdrant.upsert(
            collection_name=collection_name,
            points=points
        )
    db: Session = next(get_db())  # 拿到数据库连接
    template = TemplateModel(
                filename=file.filename,
                content_text=content
            )
    insert_template(db,template)


from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse
from docx import Document
import os
import shutil
from ..core.show_dir import docx_to_markdown,split_markdown,upload_articles,parse_case,upload_case,split_markdown_by_title,upload_knowledge
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from qdrant_client.models import PointStruct, VectorParams, Distance

model =  SentenceTransformer("shibing624/text2vec-base-chinese")
qdrant = QdrantClient(host="localhost", port=6333)

router = APIRouter()
UPLOAD_DIR = "temp"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload_articles/")
async def upload_docx(file: UploadFile = File(...)):
    if not file.filename.endswith(".docx"):
        return JSONResponse(status_code=400, content={"error": "仅支持 .docx 文件"})

    # 保存上传的文件
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # 转换为 markdown + 分段
    markdown_text = docx_to_markdown(file_path)
    chunks = split_markdown(markdown_text, max_chars=500)
    collection_name="law_articles"
    upload_articles(collection_name,qdrant,chunks,file.filename)


@router.post("/upload_cases/")
async def upload_docx(file: UploadFile = File(...)):
    if not file.filename.endswith(".docx"):
        return JSONResponse(status_code=400, content={"error": "仅支持 .docx 文件"})

    # 保存上传的文件
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # 转换为 markdown + 分段
    markdown_text = docx_to_markdown(file_path)
    # chunks = split_markdown(markdown_text, max_chars=500)
    data=parse_case(markdown_text)
    collection_name="law_cases"
    upload_case(collection_name,qdrant,case=data)

@router.post("/upload_knowledge/")
async def upload_docx(file: UploadFile = File(...)):
    if not file.filename.endswith(".docx"):
        return JSONResponse(status_code=400, content={"error": "仅支持 .docx 文件"})

    # 保存上传的文件
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # 转换为 markdown + 分段
    markdown_text = docx_to_markdown(file_path)
    # chunks = split_markdown(markdown_text, max_chars=500)
    data=split_markdown_by_title(markdown_text)
    collection_name="law_knowledge"
    upload_knowledge(collection_name,qdrant,data,file.filename)

@router.get("/get_dir")
async def get_files(collection_name, qdrant):
    file_entries = {}
    offset = None
    while True:
        scroll_result, next_page = qdrant.scroll(
            collection_name=collection_name,
            with_payload=True,
            limit=256,  # 每页不宜太大
            offset=offset
        )
        for point in scroll_result:
            payload = point.payload
            if '案件名' in payload and 'timestamp' in payload:
                fname = payload['案件名']
                if fname not in file_entries or payload['timestamp'] < file_entries[fname]:
                    file_entries[fname] = payload['timestamp']
        if next_page is None:
            break
        offset = next_page

    sorted_files = sorted(file_entries.items(), key=lambda x: x[1], reverse=True)
    return [f[0] for f in sorted_files]
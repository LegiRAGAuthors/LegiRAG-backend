import datetime
import uuid
from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse
from docx import Document
import os
import shutil
from ..core.show_dir import docx_to_markdown,split_markdown,parse_case,split_markdown_by_title,extract_text_from_docx
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from qdrant_client.models import PointStruct, VectorParams, Distance
from zhipuai import ZhipuAI

model =  SentenceTransformer("shibing624/text2vec-base-chinese")
qdrant = QdrantClient(host="localhost", port=6333)
client = ZhipuAI(api_key="d5a1b22f8d1846a680c0eaad982904da.pH397fS3z5A1H1gO")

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
    blocks = split_markdown(markdown_text, max_chars=500)
    collection_name="law_articles"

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
    case=parse_case(markdown_text)
    collection_name="law_cases"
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
    if points:
        qdrant.upsert(
            collection_name=collection_name,
            points=points
        )
    else:
        print(f"Skipped empty file:{dir}{file.filename}")

@router.get("/get_dir")
async def get_files(collection_name):
    file_entries = {}
    offset = None
    if collection_name=="law_cases":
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
    elif collection_name=="law_knowledge":
        while True:
            scroll_result, next_page = qdrant.scroll(
                collection_name=collection_name,
                with_payload=True,
                limit=256,  # 每页不宜太大
                offset=offset
            )
            for point in scroll_result:
                payload = point.payload
                if 'source_file' in payload and 'timestamp' in payload:
                    fname = payload['source_file']
                    if fname not in file_entries or payload['timestamp'] < file_entries[fname]:
                        file_entries[fname] = payload['timestamp']
            if next_page is None:
                break
            offset = next_page
    elif collection_name=="law_articles":
        while True:
            scroll_result, next_page = qdrant.scroll(
                collection_name=collection_name,
                with_payload=True,
                limit=256,  # 每页不宜太大
                offset=offset
            )
            for point in scroll_result:
                payload = point.payload
                if 'source_file' in payload and 'timestamp' in payload:
                    fname = payload['source_file']
                    if fname not in file_entries or payload['timestamp'] < file_entries[fname]:
                        file_entries[fname] = payload['timestamp']
            if next_page is None:
                break
            offset = next_page
    elif collection_name=="law_templates":
        while True:
            scroll_result, next_page = qdrant.scroll(
                collection_name=collection_name,
                with_payload=True,
                limit=256,  # 每页不宜太大
                offset=offset
            )
            for point in scroll_result:
                payload = point.payload
                if 'filename' in payload and 'timestamp' in payload:
                    fname = payload['filename']
                    if fname not in file_entries or payload['timestamp'] < file_entries[fname]:
                        file_entries[fname] = payload['timestamp']
            if next_page is None:
                break
            offset = next_page
    sorted_files = sorted(file_entries.items(), key=lambda x: x[1], reverse=True)
    return [f[0] for f in sorted_files]

@router.post("/upload_template/")
async def upload_docx(file: UploadFile = File(...)):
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
    if points:
        qdrant.upsert(
            collection_name=collection_name,
            points=points
        )


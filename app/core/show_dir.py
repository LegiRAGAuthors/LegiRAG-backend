import datetime
import re
from typing import Dict
from docx import Document
from zhipuai import ZhipuAI
import uuid
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from qdrant_client.models import PointStruct, VectorParams, Distance
from .paser_law import find_law_article_by_arabic_id

model =  SentenceTransformer("shibing624/text2vec-base-chinese")
qdrant = QdrantClient(host="10.54.11.157", port=6333,timeout=30.0)
client = ZhipuAI(api_key="d5a1b22f8d1846a680c0eaad982904da.pH397fS3z5A1H1gO")

# 将word转换为makedown
def docx_to_markdown(file_path: str) -> str:
    doc = Document(file_path)
    md_lines = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style = para.style.name.lower()

        if "heading" in style:
            try:
                level = int(''.join(filter(str.isdigit, style)))
                md_lines.append("#" * level + " " + text)
            except:
                md_lines.append(text)
        else:
            md_lines.append(text)

    return "\n\n".join(md_lines)


def split_markdown(md_text: str, max_chars: int = 500) -> list:
    paragraphs = md_text.split("\n\n")
    chunks = []
    current_chunk = ""

    for para in paragraphs:
        if len(current_chunk) + len(para) < max_chars:
            current_chunk += para + "\n\n"
        else:
            chunks.append(current_chunk.strip())
            current_chunk = para + "\n\n"

    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks


# def upload_articles(collection_name,blocks,filename):
#     """
#     collection_name:要加入到哪个collection里面，现在有：law_articles、law_cases law_knowledge
#     blocks:要插入的分割好的文本
#     filename:文本名称
#     """
#     points = []
#     for block in blocks:
#         timestamp = datetime.datetime.now().isoformat()
#         vector = model.encode(block).tolist()
#         points.append(
#             PointStruct(
#                 id=str(uuid.uuid4()),
#                 vector=vector,
#                 payload={
#                     "source_file": filename,
#                     "content": block,
#                     "timestamp":timestamp
#                 }
#             )
#         )
#     if points:  # 如果当前文件解析出的内容不为空才执行 upsert
#         qdr.upsert(
#             collection_name=collection_name,
#             points=points
#         )
#     else:
#         print(f"Skipped empty file: {filename}")


def parse_case(text: str) -> Dict:
    # with open(file_path, 'r', encoding='utf-8') as f:
    #     text = f.read()

    # 提取事实描述
    fact_match = re.search(r'\*\*事实描述:\*\*\s*(.*?)\n\s*\*\*标注信息:\*\*', text, re.S)
    fact = fact_match.group(1).strip() if fact_match else ""

    # 提取标注信息
    def extract(pattern, default=""):
        match = re.search(pattern, text)
        return match.group(1).strip() if match else default

    law_id_str = extract(r'\*\*相关法条:\*\*\s*(.*)')
    law_ids = [int(i.strip()) for i in law_id_str.split(',') if i.strip().isdigit()]
    laws=''
    for id in law_ids:
        laws+=find_law_article_by_arabic_id(id)
        laws+=' '
    timestamp = datetime.datetime.now().isoformat()
    try:
        response=client.chat.completions.create(
            model="GLM-4-Flash-250414",
            messages=[{"role":"user","content":f"请阅读以下案例内容,为该案例起一个简洁、准确、有辨识度的名字（10字以内）。案例内容：{fact},返回一个名字即可"}],
        )
        case_name=response.choices[0].message.content
    except Exception as e:
        # logger.info(f"⚠️ 处理文件 {file_path} 时出错，原因：{e}")
        return None  # 跳过该文件
    payload = {
        "事实描述":fact,
        "被告": extract(r'\*\*被告:\*\*\s*(.*)'),
        "罚款": extract(r'\*\*罚款:\*\*\s*(.*)'),
        "罪名": extract(r'\*\*罪名:\*\*\s*(.*)'),
        "相关法条":laws,
        "死刑": extract(r'\*\*死刑:\*\*\s*(.*)'),
        "无期徒刑": extract(r'\*\*无期徒刑:\*\*\s*(.*)'),
        "有期徒刑": extract(r'\*\*有期徒刑:\*\*\s*(.*)'),
        "案件名":case_name,
        "timestamp":timestamp
    }

    return {
        "fact": fact,
        "payload": payload
    }

# def upload_case(collection_name:str,client,case):
#     # case = parse_case(file_path)
#     if case is None:
#         return
#     vector = model.encode(case['fact'])

#     point = PointStruct(
#         id=str(uuid.uuid4()),
#         vector=vector.tolist(),
#         payload=case['payload']
#     )
#     # logger.info(f"当前文件的案件名为:{case['payload']['案件名']}")
#     client.upsert(
#         collection_name=collection_name,
#         points=[point]
#     )

def split_markdown_by_title(content, title_pattern=r"^###\s*(.*)"):
    """
    读取 Markdown 文件，并按照指定标题分块。
    
    Args:
        file_path (str): Markdown 文件路径
        title_pattern (str): 用于匹配标题的正则表达式（默认匹配 ### 标题）

    Returns:
        List[Dict]: 每个块是一个 dict，包含 id、title、text
    """
    # with open(file_path, "r", encoding="utf-8") as f:
    #     content = f.read()

    # 使用正则查找所有标题及其位置
    matches = list(re.finditer(title_pattern, content, flags=re.MULTILINE))
    blocks = []

    for i, match in enumerate(matches):
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        title = match.group(1).strip()
        text = content[start:end].strip()
        block = {
            "title": title,
            "text": text
        }
        blocks.append(block)
    
    return blocks

# def upload_knowledge(collection_name,client,blocks,filename):
#     points=[]
#     for block in blocks:
#         timestamp=datetime.datetime.now().isoformat()
#         vector=model.encode(block["text"]).tolist()
#         points.append(
#             PointStruct(
#                 id=point_id,
#                 vector=vector,
#                 payload={
#                     "source_file":dir,
#                     "timestamp":timestamp,
#                     "title":block["title"],
#                     "content":block["text"],
#                 }
#             )
#         )
#         point_id+=1
#     if points:
#         client.upsert(
#             collection_name=collection_name,
#             points=points
#         )
#     else:
#         print(f"Skipped empty file:{dir}{filename}")

def extract_text_from_docx(file_path):
    doc = Document(file_path)
    return '\n'.join([para.text for para in doc.paragraphs])
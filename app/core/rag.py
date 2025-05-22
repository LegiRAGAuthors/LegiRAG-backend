# app/core/rag.py
from typing import List

from zhipuai import ZhipuAI
from modelscope.pipelines import pipeline
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from ..models import UserModel, ChatModel, QAPairModel
from ..schemas import  User
# import chromadb
import numpy as np
import heapq
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer


_embedding =  SentenceTransformer("shibing624/text2vec-base-chinese")
qdrant = QdrantClient(host="localhost", port=6333)
client = ZhipuAI(api_key="d5a1b22f8d1846a680c0eaad982904da.pH397fS3z5A1H1gO")
collections = qdrant.get_collections().collections


def get_k_info(question_text:str,k:int):
    question_vector=_embedding.encode(question_text).tolist()
    all_results=[]
    for collection in collections:
        collection_name=collection.name
        result=qdrant.search(
            collection_name=collection_name,
            query_vector=question_vector,
            limit=k,
            with_payload=True,
        )
        for item in result:
            all_results.append({
                "collection":collection_name,
                "id":item.id,
                "score":item.score,
                "payload":item.payload
            })
    top_k=heapq.nlargest(k,all_results,key=lambda x: x["score"])
    return top_k

def get_rag_answer_stream(question_txt: str):
    # return str,str,str,str
    """
    返回 prompt 字符串、【文档对应的名字】、以及大模型流式响应迭代器
    # """
    
    final_prompt = f"""{question_txt}"""


    response = client.chat.completions.create(
        model="glm-4-flash",
        messages=[
            {"role": "system", "content": "请回答我的问题"},
            {"role": "user", "content": final_prompt}
        ],
        stream=True
    )

    # 返回的是最终 prompt、匹配到的文档名列表（子collection名）、和流式响应生成器
    return final_prompt, None, response,None

# # 测试运行：(backend) D:\Grade3\SoftWare3\codes\iterate3_backend_core>python -m app.core.rag
# if __name__=="__main__":
#     print("=============================测最后的结果==========================")
#     results=get_k_info("合同到期房东不退押金",10)
#     for result in results:
#         print(result)
#     print("*"*100)

# def get_rag_answer_stream_v2(question_txt: str,chat_id:int):
#     # return str,str,str,str
#     """
#     返回 prompt 字符串、【文档对应的名字】、以及大模型流式响应迭代器
#     # """
#     retrieval_content = "mock" # 这里之后实现
#     final_prompt = f"{question_txt},补充内容：{retrieval_content}"
#     messages = get_messages_from_session(chat_id)
#     messages.append({"role": "user", "content": final_prompt})
#     response = client.chat.completions.create(
#         model="glm-4-flash",
#         messages=messages,
#         stream=True,
#         temperature = 0.7,
#     )
#
#     # 返回的是最终 prompt、匹配到的文档名列表（子collection名）、和流式响应生成器
#     return final_prompt, None, response, None
#
# async def get_session(chat_id: int, db: Session = Depends(SessionLocal), current_user: User = Depends(get_current_active_user)):
#     # 查询聊天记录是否存在且属于当前用户
#     chat = db.query(ChatModel).filter(ChatModel.id == chat_id, ChatModel.user_id == current_user.id).first()
#
#     if not chat:
#         raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")
#
#     # 获取该聊天记录中的所有问答对
#     qa_pairs = db.query(QAPairModel).filter(QAPairModel.chat_id == chat_id).all()
#
#     # return qa_pairs
#     return qa_pairs if qa_pairs else []
# def get_messages_from_session(
#     chat_id: int
# ):
#     qa_pairs = get_session(chat_id)
#
#     messages = [{"role": "system", "content": "你是一个智能助手,请主要回答我的问题，如果我补充的内容与之无关就忽略这些内容，如果我的补充内容与之有关则结合补充信息进行回答"}]
#     for qa in qa_pairs:
#         messages.append({"role": "user", "content": qa.user_input})
#         messages.append({"role": "assistant", "content": qa.assistant_output})
#
#     return messages



def get_session(chat_id: int, db: Session, current_user: User):
    chat = db.query(ChatModel).filter(ChatModel.id == chat_id, ChatModel.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")

    qa_pairs = db.query(QAPairModel).filter(QAPairModel.chat_id == chat_id).order_by(QAPairModel.id.asc()).all()
    return qa_pairs


def build_messages(system_prompt: str, qa_pairs: List[QAPairModel]) -> List[dict]:
    messages = [{"role": "system", "content": system_prompt}]
    for qa in qa_pairs:
        messages.append({"role": "user", "content": qa. question})
        messages.append({"role": "assistant", "content": qa.answer})
    return messages


def get_rag_answer_stream_v2(question_txt: str, chat_id: int, db: Session, current_user: User):
    retrieval_content = "mock"
    qa_pairs = get_session(chat_id, db, current_user)
    system_prompt = "你是一个智能助手,请主要回答我的问题，如果我补充的内容与之无关就忽略这些内容，如果我的补充内容与之有关则结合补充信息进行回答"
    messages = build_messages(system_prompt, qa_pairs)

    final_prompt = f"{question_txt},补充内容：{retrieval_content}"
    messages.append({"role": "user", "content": final_prompt})

    response = client.chat.completions.create(
        model="glm-4-flash",
        messages=messages,
        stream=True,
        temperature=0.7,
    )

    return final_prompt, None, response, None




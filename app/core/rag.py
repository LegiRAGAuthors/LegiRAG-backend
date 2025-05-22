# app/core/rag.py
from typing import List

from zhipuai import ZhipuAI
from modelscope.pipelines import pipeline
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from ..models import UserModel, ChatModel, QAPairModel
from ..schemas import  User
import chromadb
import numpy as np
_embedding = pipeline("sentence-embedding", "damo/nlp_corom_sentence-embedding_chinese-base")
client = ZhipuAI(api_key="d5a1b22f8d1846a680c0eaad982904da.pH397fS3z5A1H1gO")
#chroma_client = chromadb.HttpClient(host="localhost", port=8001)
# chroma_client = chromadb.HttpClient(host="10.54.2.116", port=8001)
#chroma_client = chromadb.HttpClient(host="host.docker.internal", port=8001)

# print("此处应有list_collections")
# print(chroma_client.list_collections())
# collection = chroma_client.get_collection(name='processed_collection_mapping_em')


# 将 ID 映射为子 collection 名称
# total_documents = collection.get()
# documents = {id: meta['collection_name'] for id, meta in zip(total_documents['ids'], total_documents['metadatas'])}
# documentnames= {id: meta for id, meta in zip(total_documents['ids'], total_documents['documents'])}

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



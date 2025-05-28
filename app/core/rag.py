# app/core/rag.py
import os
from typing import List, Dict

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
# qdrant = QdrantClient(host="localhost", port=6333)
# client = ZhipuAI(api_key="d5a1b22f8d1846a680c0eaad982904da.pH397fS3z5A1H1gO")
# collections = qdrant.get_collections().collections


def get_k_info(question_text:str,k:int):
    return None
    # question_vector=_embedding.encode(question_text).tolist()
    # all_results=[]
    # for collection in collections:
    #     collection_name=collection.name
    #     result=qdrant.search(
    #         collection_name=collection_name,
    #         query_vector=question_vector,
    #         limit=k,
    #         with_payload=True,
    #     )
    #     for item in result:
    #         all_results.append({
    #             "collection":collection_name,
    #             "id":item.id,
    #             "score":item.score,
    #             "payload":item.payload
    #         })
    # top_k=heapq.nlargest(k,all_results,key=lambda x: x["score"])
    return top_k

def get_rag_answer_stream(question_txt: str):
   
    return None, None, None, None
    # return str,str,str,str
    # """
    # 返回 prompt 字符串、【文档对应的名字】、以及大模型流式响应迭代器
    # # """
    
    # final_prompt = f"""{question_txt}"""


    # response = client.chat.completions.create(
    #     model="glm-4-flash",
    #     messages=[
    #         {"role": "system", "content": "请回答我的问题"},
    #         {"role": "user", "content": final_prompt}
    #     ],
    #     stream=True
    # )

    # # 返回的是最终 prompt、匹配到的文档名列表（子collection名）、和流式响应生成器
    # return final_prompt, None, response,None

# # 测试运行：(backend) D:\Grade3\SoftWare3\codes\iterate3_backend_core>python -m app.core.rag
# if __name__=="__main__":
#     print("=============================测最后的结果==========================")
#     results=get_k_info("合同到期房东不退押金",10)
#     for result in results:
#         print(result)
#     print("*"*100)

def transform_payload_to_chunk(infos: List[Dict]):
    context_parts = []

    for info in infos:
        collection = info.get('collection')
        payload = info.get('payload', {})

        if collection == 'law_knowledge':
            title = payload.get('title', '未知标题')
            content = payload.get('content', '')
            context_parts.append(f"{title} \n{content}")

        elif collection == 'law_articles':
            # file_name = payload.get('file', '未知文件')
            # file_base = os.path.splitext(file_name)[0]  # 去掉 .md 或其他后缀
            content = payload.get('content', '')
            context_parts.append(f"{content}")

        elif collection == 'law_cases':
            case_name = payload.get('案件名', '未知案件')
            fact = payload.get('事实描述', '')
            defendant = payload.get('被告', '')
            fine = payload.get('罚款', '')
            crime = payload.get('罪名', '')
            law = payload.get('相关法条', '')
            death = payload.get('死刑', '')
            life = payload.get('无期徒刑', '')
            prison = payload.get('有期徒刑', '')


            formatted_case = f"""【**案例**】：**{case_name}**"""
            if fact:
                formatted_case += f"\n**事实描述**：\n{fact}"
            if defendant:
                formatted_case += f"\n**被告**：{defendant}"
            if crime:
                formatted_case += f"\n**罪名**：{crime}"
            if fine:
                formatted_case += f"\n**罚款**：{fine}"
            if law:
                formatted_case += f"\n**相关法条**：\n{law}"
            if any([prison, life, death]):
                formatted_case += f"\n**有期徒刑**：{prison}；**无期徒刑**：{life}；**死刑**：{death}"
            context_parts.append(formatted_case)

    return context_parts
        # 暂时不格式化格式化为一个清晰的段落
        # context_parts.append(f"【来源】{source}\n{content}")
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
   
    return None, None, None, None
    # retrieval_infos = get_k_info(question_txt,5)
    # print("chrunk:",retrieval_infos)
    # formatted_chunk_list = transform_payload_to_chunk(retrieval_infos)
    # retrieval_content = "\n".join([f"{i+1}. {p}" for i, p in enumerate(formatted_chunk_list)])
    # qa_pairs = get_session(chat_id, db, current_user)
    # system_prompt = "你是一个智能助手,请主要回答我的问题，如果我补充的内容与之无关就忽略这些内容，如果我的补充内容与之有关则结合补充信息进行回答"
    # messages = build_messages(system_prompt, qa_pairs)

    # final_prompt = f"""用户问题：{question_txt}\n补充内容：\n{retrieval_content}"""

    # messages.append({"role": "user", "content": final_prompt})

    # response = client.chat.completions.create(
    #     model="glm-4-flash",
    #     messages=messages,
    #     stream=True,
    #     temperature=0,
    # )

    # return final_prompt, None, response, retrieval_content




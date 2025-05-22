# app/core/rag.py
from zhipuai import ZhipuAI
import numpy as np
import heapq
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer


_embedding =  SentenceTransformer("shibing624/text2vec-base-chinese")
qdrant = QdrantClient(host="localhost", port=6333)
client = ZhipuAI(api_key="d5a1b22f8d1846a680c0eaad982904da.pH397fS3z5A1H1gO")
collections = qdrant.get_collections().collections


def get_k_info(question_text:str,k:int):
    question_vector=_embedding(question_text).tolist()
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
    top_k=heapq.nlargest(k,all,key=lambda x: x["score"])
    return top_k

def get_rag_answer_stream(question_txt: str):
    # return str,str,str,str
    """
    返回 prompt 字符串、【文档对应的名字】、以及大模型流式响应迭代器
    # """
    
    final_prompt = f"""{question_txt}"""


    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[
            {"role": "system", "content": "请回答我的问题"},
            {"role": "user", "content": final_prompt}
        ],
        stream=True
    )

    # 返回的是最终 prompt、匹配到的文档名列表（子collection名）、和流式响应生成器
    return final_prompt, None, response,None



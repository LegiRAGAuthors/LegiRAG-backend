# app/core/rag.py
from zhipuai import ZhipuAI
from modelscope.pipelines import pipeline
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
        model="glm-4-plus",
        messages=[
            {"role": "system", "content": "请回答我的问题"},
            {"role": "user", "content": final_prompt}
        ],
        stream=True
    )

    # 返回的是最终 prompt、匹配到的文档名列表（子collection名）、和流式响应生成器
    return final_prompt, None, response,None


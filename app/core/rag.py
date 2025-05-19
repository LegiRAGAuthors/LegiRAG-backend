# app/core/rag.py
from zhipuai import ZhipuAI
from modelscope.pipelines import pipeline
import chromadb
import numpy as np
_embedding = pipeline("sentence-embedding", "damo/nlp_corom_sentence-embedding_chinese-base")
client = ZhipuAI(api_key="323c7e86733143dcaae9074667612fa6.2YV3uQFpei2PkrkZ")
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
    return None, None, None, None
    # # 1. 生成嵌入
    # question_embedding = _embedding(input={'source_sentence': [question_txt]})['text_embedding'][0]

    # # 2. 查询主集合得到相似的文档ID（这些文档的 metadata 中包含了对应子集合名称）
    # relative_collections = collection.query(
    #     query_embeddings=question_embedding,
    #     n_results=3,
    #     include=["documents"]
    # )
    # relative_documents = relative_collections.get('documents', [])[0]

    # # 3. 根据这些 ID 映射得到子 collection 的名字（文档名）
    # collection_names = []
    # reference_names = []
    # print(relative_documents)
    # for doc_id in relative_documents:
    #     collection_name = documents.get(doc_id)
    #     if collection_name:
    #         collection_names.append((doc_id, collection_name))



    # # 4. 对每个相关 collection，再次检索内容块（法条、说明等）
    # prompt = []
    # for doc_id, name in collection_names:
    #     print(name)
    #     sub_collection = chroma_client.get_collection(name=name)
    #     sub_result = sub_collection.query(
    #         query_embeddings=question_embedding,
    #         n_results=2,
    #         include=["documents"]
    #     )
    #     docs = sub_result.get("documents", [])
    #     if docs:
    #         prompt += docs[0]
    #     else:
    #         print(f"⚠️ 子集合 {name} 查询结果为空，跳过")


    # # 5. 组装最终 prompt
    # formatted_prompt = "\n".join([f"{i+1}. {p}" for i, p in enumerate(prompt)])
    # # print("formatted_prompt:")
    # # print(formatted_prompt)

    # final_prompt = f"""用户问题：{question_txt}\n补充内容：\n{formatted_prompt}"""

    # # 6. 发起流式响应
    # response = client.chat.completions.create(
    #     model="glm-4-plus",
    #     messages=[
    #         {"role": "system", "content": "请主要回答我的问题，如果我补充的内容与之无关就忽略这些内容，如果我的补充内容与之有关则结合补充信息进行回答"},
    #         {"role": "user", "content": final_prompt}
    #     ],
    #     stream=True
    # )

    # # 返回的是最终 prompt、匹配到的文档名列表（子collection名）、和流式响应生成器
    # document_names = [name for _, name in collection_names]
    # return final_prompt, document_names, response,formatted_prompt


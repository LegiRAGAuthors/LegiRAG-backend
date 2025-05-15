# '''
# 将请求的问题进行embedding，然后通过相似度查找找到最相关的3个集合，
# 再从中使用相似度查找找到最相关的2个内容，
# 然后整合为Prompt发送给大模型api得到回答
# '''
# from fastapi import FastAPI
# from pydantic import BaseModel
# from zhipuai import ZhipuAI
# import chromadb
# from modelscope.pipelines import pipeline
# from modelscope.utils.constant import Tasks
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi import APIRouter, Depends, HTTPException, status

# from chromadb.config import Settings

# # settings_ = Settings(
# #     chroma_api_impl="rest",
# #     chroma_server_host="localhost",
# #     chroma_server_http_port=8001,
# #     authentication='disable'
# # )

# chroma_client = chromadb.HttpClient(host="localhost",port=8001)
# _embedding = pipeline(Tasks.sentence_embedding, "damo/nlp_corom_sentence-embedding_chinese-base")
# client=ZhipuAI(api_key="323c7e86733143dcaae9074667612fa6.2YV3uQFpei2PkrkZ")
# collection=chroma_client.get_collection(name='processed_collection_mapping_em')
# # app=FastAPI()
# router = APIRouter()

#将文件名和collection名数据结构转换为字典
# total_documents=collection.get()
# documents={}
# for id, metadata in zip(total_documents['ids'],total_documents['metadatas']):
#     documents[id]=metadata['collection_name']

# #定义请求体
# class RagQuestion(BaseModel):
#     question:str

# @router.post("/answer")
# async def rag_result(question:RagQuestion):
#     results={}
#     #检索TODO
#     question_txt=question.question
#     question_embedding=_embedding(input={'source_sentence':[question_txt]})['text_embedding'][0]
#     #查找最相关的文件
#     relative_collections=collection.query(
#         query_embeddings=question_embedding,
#         n_results=3,
#         include=["documents"]
#     )
#     relative_ducuments=relative_collections.get('documents',[])[0]
#     # print(relative_ducuments)

#     #初始化prompt
#     prompt=[]
#     #从各个相关文件中查找最相关的数据块（法条）并补充prompt
#     collection_names=[]
#     for document in relative_ducuments:
#         collection_names.append(documents[document])
#     # print(collection_names)
#     for name in collection_names:
#         sub_collection=chroma_client.get_collection(name=name)
#         sub_result=sub_collection.query(
#             query_embeddings=question_embedding,
#             n_results=2,
#             include=['documents']
#         )
#         sub_info=sub_result.get('documents',[])[0]
#         # print(sub_info)
#         for info in sub_info:
#             prompt.append(info)

#     #生成TODO
#     final_prompt=f"""
#     用户问题：{question_txt}
#     补充内容：{prompt}
#     """

#     response=client.chat.completions.create(
#         model="glm-4-plus",
#         messages=[
#             {
#             "role":"system","content":"请结合我的问题以及我补充的内容进行回答"
#             },
#             {
#                 "role":"user","content":final_prompt
#             }
#         ],
#     )
#     results['answer']=response.choices[0].message.content
#     results['conference']=relative_ducuments
#     return results
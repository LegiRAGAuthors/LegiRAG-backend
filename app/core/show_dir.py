# import datetime
# import uuid
# from qdrant_client import QdrantClient
# from sentence_transformers import SentenceTransformer
# from qdrant_client.models import PointStruct, VectorParams, Distance

# model =  SentenceTransformer("shibing624/text2vec-base-chinese")
# qdrant = QdrantClient(host="localhost", port=6333)

# def get_files(collection_name, client):
#     file_entries = {}
#     offset = None
#     while True:
#         scroll_result, next_page = client.scroll(
#             collection_name=collection_name,
#             with_payload=True,
#             limit=256,  # 每页不宜太大
#             offset=offset
#         )
#         for point in scroll_result:
#             payload = point.payload
#             if '案件名' in payload and 'timestamp' in payload:
#                 fname = payload['案件名']
#                 if fname not in file_entries or payload['timestamp'] < file_entries[fname]:
#                     file_entries[fname] = payload['timestamp']
#         if next_page is None:
#             break
#         offset = next_page

#     sorted_files = sorted(file_entries.items(), key=lambda x: x[1], reverse=True)
#     return [f[0] for f in sorted_files]



# def add_articles(collection_name,client,blocks,filename):
#     """
#     collection_name:要加入到哪个collection里面，现在有：law_articles、law_cases law_knowledge
#     client:qdrant_client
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
#         client.upsert(
#             collection_name=collection_name,
#             points=points
#         )
#     else:
#         print(f"Skipped empty file: {filename}")

    


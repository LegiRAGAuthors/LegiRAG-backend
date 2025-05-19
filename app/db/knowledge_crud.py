# import csv
# import datetime
# import os
# from sqlalchemy.ext.asyncio import AsyncSession

# async def create_prompt_dataset(
#     db: AsyncSession,
#     file_bytes: bytes,
#     filename: str,
#     user_id: int
# ) -> KnowledgeCreateResponse:
#     if not filename.endswith(".csv"):
#         raise ValueError("仅支持上传CSV文件")

#     os.makedirs(UPLOAD_DIR, exist_ok=True)
#     filepath = os.path.join(UPLOAD_DIR, f"{user_id}_{int(datetime.datetime.utcnow().timestamp())}_{filename}")

#     with open(filepath, "wb") as f:
#         f.write(file_bytes)

#     with open(filepath, "r", encoding="utf-8") as f:
#         reader = csv.reader(f)
#         datanums = sum(1 for _ in reader) - 1  # exclude header

#     dataset = PromptDataset(
#         datasetname=name,
#         datanums=datanums,
#         createtime=datetime.datetime.utcnow(),
#         tasknum=0,
#         userid=user_id,
#         path=filepath,
#         description=description
#     )
#     db.add(dataset)
#     await db.commit()
#     await db.refresh(dataset)

#     return PromptDatasetCreateResponse(
#         id=dataset.datasetid,
#         name=dataset.datasetname,
#         description=dataset.description or ""
#     )
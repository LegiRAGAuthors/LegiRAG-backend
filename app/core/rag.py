# app/core/rag.py
import os
from typing import List, Dict

from zhipuai import ZhipuAI
from modelscope.pipelines import pipeline
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from ..models.ReminderChatModel import ReminderChatModel
from ..models.ReminderQAPairModel import ReminderQAPairModel
from ..models import UserModel, ChatModel, QAPairModel,SuggestChatModel,SuggestQAPairModel
from ..schemas import User
# import chromadb
import numpy as np
import heapq
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from .rerank import reranker_cohere

client = ZhipuAI(api_key="d5a1b22f8d1846a680c0eaad982904da.pH397fS3z5A1H1gO")
qdrant = QdrantClient(host="10.54.11.157", port=6333)
# qdrant = QdrantClient(host="localhost", port=6333)
collections = qdrant.get_collections().collections
_embedding = SentenceTransformer("shibing624/text2vec-base-chinese")
collection_names=['law_articles','law_cases','law_knowledge']


def get_k_info(question_text: str, k: int):
    question_vector = _embedding.encode(question_text).tolist()
    all_results = []
    for collection_name in collection_names:
        # collection_name = collection.name
        result = qdrant.search(
            collection_name=collection_name,
            query_vector=question_vector,
            limit=k,
            with_payload=True,
        )
        for item in result:
            all_results.append({
                "collection": collection_name,
                "id": item.id,
                "score": item.score,
                "payload": item.payload
            })
    top_k = heapq.nlargest(k, all_results, key=lambda x: x["score"])
    return top_k


# 优化点3-业务侧做阈值过滤 —— 避免llm因为相关性较低的chunk跑偏，或者返回给前段时让用户体验感和信任度降低
def filter_retrieval_by_score(retrievals: List[Dict], threshold=0.7, min_k=5) -> List[Dict]:
    if not retrievals:
        return []

    # Step 1: 先筛选出得分高于阈值的
    filtered = [r for r in retrievals if r['score'] >= threshold]

    # Step 2: 如果数量不足 min_k，从剩下的低分中补足
    if len(filtered) < min_k:
        remaining = [r for r in retrievals if r not in filtered]
        # 按分数从高到低排序
        remaining_sorted = sorted(remaining, key=lambda r: r['score'], reverse=True)
        # 补足缺少的数量
        needed = min_k - len(filtered)
        filtered += remaining_sorted[:needed]

    # Step 3: 最多保留 min_k 个（防止重复补超）
    return filtered[:min_k]


# 新增：将上下文问答+当前问题传入 LLM，生成“适用于检索的完整问题”
def rewrite_query_with_history(qa_pairs, current_question: str) -> str:
    # 只取最后 2 轮对话即可，避免 prompt 太长
    history = "\n".join([f"Q: {qa.question}\nA: {qa.answer}" for qa in qa_pairs[-2:]])
    prompt = f"""你是一个智能助手。下面是之前用户和你的对话内容：
{history}
现在用户继续提问：“{current_question}”
请你根据上下文，将这个问题改写为一个语义完整、适合用来检索法律资料的问题："""

    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    return response.choices[0].message.content.strip()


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

def get_session_reminder(chat_id: int, db: Session, current_user: User):
    chat = db.query(ReminderChatModel).filter(ReminderChatModel.id == chat_id, ReminderChatModel.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")

    qa_pairs = db.query(ReminderQAPairModel).filter(ReminderQAPairModel.chat_id == chat_id).order_by(ReminderQAPairModel.id.asc()).all()
    return qa_pairs

def get_session_suggest(chat_id: int, db: Session, current_user: User):
    chat = db.query(SuggestChatModel).filter(SuggestChatModel.id == chat_id, SuggestChatModel.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found or does not belong to the current user")

    qa_pairs = db.query(SuggestQAPairModel).filter(SuggestQAPairModel.chat_id == chat_id).order_by(SuggestQAPairModel.id.asc()).all()
    return qa_pairs

def build_messages(system_prompt: str, qa_pairs: List[QAPairModel]) -> List[dict]:
    messages = [{"role": "system", "content": system_prompt}]
    for qa in qa_pairs:
        messages.append({"role": "user", "content": qa.question})
        messages.append({"role": "assistant", "content": qa.answer})
    return messages


def get_rag_answer_stream_v2(question_txt: str, chat_id: int, db: Session, current_user: User):
    retrieval_infos = get_k_info(question_txt, 5)
    print("chrunk:", retrieval_infos)
    formatted_chunk_list = transform_payload_to_chunk(retrieval_infos)
    retrieval_content = "\n".join([f"{i + 1}. {p}" for i, p in enumerate(formatted_chunk_list)])
    qa_pairs = get_session(chat_id, db, current_user)
    system_prompt = "你是一个智能助手,请主要回答我的问题，如果我补充的内容与之无关就忽略这些内容，如果我的补充内容与之有关则结合补充信息进行回答"
    messages = build_messages(system_prompt, qa_pairs)

    final_prompt = f"""用户问题：{question_txt}\n补充内容：\n{retrieval_content}"""
    messages.append({"role": "user", "content": final_prompt})

    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=messages,
        stream=True,
        temperature=0,
    )

    return final_prompt, None, response, retrieval_content

def get_rag_answer_stream_v6(question_txt: str, chat_id: int, db: Session, current_user: User):
    # Step 1: 获取历史问答上下文
    qa_pairs = get_session(chat_id, db, current_user)

    # 优化点1 检索问题 —— 应对多轮对话
    # Step 2: 使用历史问答改写当前问题为“用于检索的版本”
    if len(qa_pairs) >= 1:
        question_txt = rewrite_query_with_history(qa_pairs, question_txt)

    # Step 3: 检索
    retrieval_infos = get_k_info(question_txt, 10)

    # step4 过滤检索chunk
    # 优化点2 —— 应对llm回答错误以及chunk相关性低的
    threshold = 0.7
    filter_retrieval_infos = filter_retrieval_by_score(retrieval_infos, threshold)

    formatted_chunk_list = transform_payload_to_chunk(filter_retrieval_infos)
    # 重排序
    rerank_chunk_list = reranker_cohere.rerank(question_txt, formatted_chunk_list, 5,0.5)
    print("chunk size : ", len(rerank_chunk_list))
    retrieval_content = "\n".join([f"{i + 1}. {p}" for i, p in enumerate(rerank_chunk_list)])
    # print(retrieval_content)

    # 优化点3 —— 应对参考资料无效导致的回答混淆
    system_prompt = """
    你是一名法律智能问答助手，任务是基于提供的资料和问题，生成内容准确、逻辑清晰、语言中立的回答。
    请保持客观、不偏不倚，不虚构未知信息。
    """

    messages = build_messages(system_prompt, qa_pairs)

    final_prompt = f"""
    ## 用户提问：
    {question_txt}

    ## 请参考以下资料进行回答（如无关请忽略）：
    {retrieval_content}

    ## 回答要求：
    - 优先引用资料中的内容进行回答；
    - 如果资料中无相关信息，也可以根据你已有的知识判断,如果你没有相关知识，请不要凭空构造。
    """

    messages.append({"role": "user", "content": final_prompt})

    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=messages,
        stream=True,
        temperature=0,
    )

    return final_prompt, None, response, retrieval_content
def get_rag_answer_stream_v5(question_txt: str, chat_id: int, db: Session, current_user: User):
    # Step 1: 获取历史问答上下文
    qa_pairs = get_session(chat_id, db, current_user)

    # 优化点1 检索问题 —— 应对多轮对话
    # Step 2: 使用历史问答改写当前问题为“用于检索的版本”
    if len(qa_pairs) >= 1:
        question_txt = rewrite_query_with_history(qa_pairs, question_txt)

    # Step 3: 检索
    retrieval_infos = get_k_info(question_txt, 10)

    # step4 过滤检索chunk
    # 优化点2 —— 应对llm回答错误以及chunk相关性低的
    threshold = 0.7
    filter_retrieval_infos = filter_retrieval_by_score(retrieval_infos, threshold)

    formatted_chunk_list = transform_payload_to_chunk(filter_retrieval_infos)
    # 重排序
    rerank_chunk_list = reranker_cohere.rerank(question_txt, formatted_chunk_list, 5,0.5)
    print("chunk size : ", len(rerank_chunk_list))
    retrieval_content = "\n".join([f"{i + 1}. {p}" for i, p in enumerate(rerank_chunk_list)])
    # print(retrieval_content)

    # 优化点3 —— 应对参考资料无效导致的回答混淆
    system_prompt = """
    你是一名法律智能问答助手，任务是基于提供的资料和问题，生成内容准确、逻辑清晰、语言中立的回答。
    请保持客观、不偏不倚，不虚构未知信息。
    """

    messages = build_messages(system_prompt, qa_pairs)

    final_prompt = f"""
    ## 用户提问：
    {question_txt}

    ## 请参考以下资料进行回答（如无关请忽略）：
    {retrieval_content}

    ## 回答要求：
    - 优先引用资料中的内容进行回答；
    - 如资料不足，可在保证准确的前提下补充你已知的通识知识；
    - 严禁编造资料中未提及的内容或你不知道的内容；
    """

    messages.append({"role": "user", "content": final_prompt})

    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=messages,
        stream=True,
        temperature=0,
    )

    return final_prompt, None, response, retrieval_content

def get_rag_answer_stream_v4(question_txt: str, chat_id: int, db: Session, current_user: User):
    # Step 1: 获取历史问答上下文
    qa_pairs = get_session(chat_id, db, current_user)

    # 优化点1 检索问题 —— 应对多轮对话
    # Step 2: 使用历史问答改写当前问题为“用于检索的版本”
    if len(qa_pairs) >= 1:
        question_txt = rewrite_query_with_history(qa_pairs, question_txt)

    # Step 3: 检索
    retrieval_infos = get_k_info(question_txt, 10)

    # step4 过滤检索chunk
    # 优化点2 —— 应对llm回答错误以及chunk相关性低的
    threshold = 0.7
    filter_retrieval_infos = filter_retrieval_by_score(retrieval_infos, threshold)

    formatted_chunk_list = transform_payload_to_chunk(filter_retrieval_infos)
    # 重排序
    rerank_chunk_list = reranker_cohere.rerank(question_txt, formatted_chunk_list, 5)
    print("chunk size : ", len(rerank_chunk_list))
    retrieval_content = "\n".join([f"{i + 1}. {p}" for i, p in enumerate(rerank_chunk_list)])
    # print(retrieval_content)

    # 优化点3 —— 应对参考资料无效导致的回答混淆
    system_prompt = """
    你是一名法律智能问答助手，任务是基于提供的资料和问题，生成内容准确、逻辑清晰、语言中立的回答。
    请保持客观、不偏不倚，不虚构未知信息。
    """

    messages = build_messages(system_prompt, qa_pairs)

    final_prompt = f"""
    ## 用户提问：
    {question_txt}

    ## 请参考以下资料进行回答（如无关请忽略）：
    {retrieval_content}

    ## 回答要求：
    - 优先引用资料中的内容进行回答；
    - 如资料不足，可在保证准确的前提下补充你已知的通识知识；
    - 严禁编造资料中未提及的内容或你不知道的内容；
    """

    messages.append({"role": "user", "content": final_prompt})

    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=messages,
        stream=True,
        temperature=0,
    )

    return final_prompt, None, response, retrieval_content


def get_rag_answer_stream_v3(question_txt: str, chat_id: int, db: Session, current_user: User):
    # Step 1: 获取历史问答上下文
    qa_pairs = get_session(chat_id, db, current_user)

    # 优化点1 检索问题 —— 应对多轮对话
    # Step 2: 使用历史问答改写当前问题为“用于检索的版本”
    if len(qa_pairs) >= 1:
        question_txt = rewrite_query_with_history(qa_pairs, question_txt)

    # Step 3: 检索
    retrieval_infos = get_k_info(question_txt, 5)

    # step4 过滤检索chunk
    # 优化点2 —— 应对llm回答错误以及chunk相关性低的
    threshold = 0.7
    filter_retrieval_infos = filter_retrieval_by_score(retrieval_infos, threshold,2)
    formatted_chunk_list = transform_payload_to_chunk(filter_retrieval_infos)
    print("chunk size : ", len(formatted_chunk_list))
    retrieval_content = "\n".join([f"{i + 1}. {p}" for i, p in enumerate(formatted_chunk_list)])
    # print(retrieval_content)
    system_prompt = "你是一个智能助手,请主要回答我的问题，如果我补充的内容与之无关就忽略这些内容，如果我的补充内容与之有关则结合补充信息进行回答"
    messages = build_messages(system_prompt, qa_pairs)

    # 优化点3 —— 应对参考资料无效导致的回答混淆
    final_prompt = f"""用户问题：{question_txt}

    【补充信息】：
    {retrieval_content}

    请结合以上资料进行回答，如果资料中无相关信息，也可以根据你已有的知识判断,如果你没有相关知识，请不要凭空构造。"""

    messages.append({"role": "user", "content": final_prompt})

    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=messages,
        stream=True,
        temperature=0,
    )

    return final_prompt, None, response, retrieval_content

import time
def get_rag_answer_stream(question_txt: str, chat_id: int, db: Session, current_user: User):
    # return str,str,str,str
    """
    返回 prompt 字符串、【文档对应的名字】、以及大模型流式响应迭代器
    # """

    final_prompt = f"""{question_txt}"""
    # =======等会儿删
    qa_pairs = get_session(chat_id, db, current_user)
    system_prompt = "你是一个智能助手,请回答我的问题。"
    messages = build_messages(system_prompt, qa_pairs)
    messages.append({"role": "user", "content": final_prompt})
    # =======
    time.sleep(1)

    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=messages,
        stream=True,
        temperature=0,
    )

    # 返回的是最终 prompt、匹配到的文档名列表（子collection名）、和流式响应生成器
    return final_prompt, None, response, None

def get_rag_answer_stream_reminder(question_txt: str, chat_id: int, db: Session, current_user: User):
    # return str,str,str,str
    """
    返回 prompt 字符串、【文档对应的名字】、以及大模型流式响应迭代器
    # """
    qa_pairs = get_session_reminder(chat_id, db, current_user)

    # 
    # 使用历史问答改写当前问题为“用于检索的版本”
    if len(qa_pairs) >= 1:
        question_txt = rewrite_query_with_history(qa_pairs, question_txt)

    final_prompt = f"""{question_txt}"""
    time.sleep(1)

    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[
            {"role": "system", "content": "请回答我的问题"},
            {"role": "user", "content": final_prompt}
        ],
        stream=True,
        temperature=0,
    )

    # 返回的是最终 prompt、匹配到的文档名列表（子collection名）、和流式响应生成器
    return final_prompt, None, response, None

def get_rag_answer_stream_suggest(question_txt: str, chat_id: int, db: Session, current_user: User):
    # return str,str,str,str
    """
    返回 prompt 字符串、【文档对应的名字】、以及大模型流式响应迭代器
    # """
    qa_pairs = get_session_suggest(chat_id, db, current_user)

    # 
    # 使用历史问答改写当前问题为“用于检索的版本”
    if len(qa_pairs) >= 1:
        question_txt = rewrite_query_with_history(qa_pairs, question_txt)
    final_prompt = f"""{question_txt}"""
    time.sleep(1)

    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[
            {"role": "system", "content": "请回答我的问题"},
            {"role": "user", "content": final_prompt}
        ],
        stream=True,
        temperature=0,
    )

    # 返回的是最终 prompt、匹配到的文档名列表（子collection名）、和流式响应生成器
    return final_prompt, None, response, None
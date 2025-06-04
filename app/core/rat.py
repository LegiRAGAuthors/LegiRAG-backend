# RAG + SoT
from ..core.rag import get_session,get_k_info,rewrite_query_with_history,filter_retrieval_by_score,transform_payload_to_chunk,build_messages
from ..core.rag import client
from ..core.rerank import reranker_cohere
from sqlalchemy.orm import Session

from ..schemas import User
import time
from typing import List, Tuple

def flatten_contexts(nested: List[List[str]]) -> List[str]:
    flat = [item for sublist in nested for item in sublist]
    return list(dict.fromkeys(flat))  # 去重并保持顺序
def get_rag_answer_stream_v7(question_txt: str, chat_id: int, db: Session, current_user: User):
    # Step 1: 获取历史上下文
    qa_pairs = get_session(chat_id, db, current_user)

    # Step 2: 改写问题（考虑历史问答）
    if len(qa_pairs) >= 1:
        question_txt = rewrite_query_with_history(qa_pairs, question_txt)

    # Step 3: 使用 LLM 拆解子问题（Self-Ask）带 Retry 和 Few-shot
    sub_questions = generate_sub_questions(question_txt)

    # Step 4: 针对子问题逐个检索 + 过滤 + 重排
    sub_contexts = []
    for subq in sub_questions:
        sub_infos = get_k_info(subq, 10)
        filtered = filter_retrieval_by_score(sub_infos, 0.7)
        chunks = transform_payload_to_chunk(filtered)
        reranked = reranker_cohere.rerank(subq, chunks, top_k=2, score=0.5)
        sub_contexts.append(reranked)  # 只存 reranked chunk list，不再带 subq

    # Step 5: 构造多阶段思维链 Prompt
    system_prompt = """
你是一名法律智能问答助手，任务是基于提供的资料和问题，生成内容准确、逻辑清晰、语言中立的回答。
请保持客观、不偏不倚，不虚构未知信息。
"""
    messages = build_messages(system_prompt, qa_pairs)

    multi_context_prompt = f"""
## 原始用户问题：
{question_txt}

我们将通过以下子问题逐步推理：
"""
    for i, (subq, chunks) in enumerate(zip(sub_questions, sub_contexts)):
        context_str = "\n".join([f"{j+1}. {c}" for j, c in enumerate(chunks)])
        multi_context_prompt += f"""

第{i+1}步：
- 子问题：{subq}
- 参考资料：
{context_str}
"""

    multi_context_prompt += """

## 回答要求：
- 请你结合所有步骤的信息，逐步推理，最终回答原始问题；
- 优先引用资料中的内容进行回答；
- 如果资料中无相关信息，也可以根据你已有的知识判断,如果你没有相关知识，请不要凭空构造。
"""
    messages.append({"role": "user", "content": multi_context_prompt})

    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=messages,
        stream=True,
        temperature=0,
    )
    retrieval_content = flatten_contexts(sub_contexts)
    retrieval_content = "\n".join([f"{i + 1}. {p}" for i, p in enumerate(retrieval_content)])
    return multi_context_prompt, None, response, retrieval_content  # sub_contexts 为 List[List[str]]



def generate_sub_questions(question: str, max_retries=3, retry_delay=1) -> List[str]:
    """
    使用 LLM 拆解原始复杂问题为若干子问题，包含 retry 机制和 Few-shot 规范
    """
    prompt = build_subquestion_prompt(question)

    for attempt in range(max_retries):
        try:
            resp = client.chat.completions.create(
                model="glm-4-plus",
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
            )
            output = resp.choices[0].message.content
            sub_questions = parse_question_list(output)
            # 简单校验有效子问题数量
            if 2 <= len(sub_questions) <= 4:
                return sub_questions
        except Exception as e:
            print(f"generate_sub_questions attempt {attempt + 1} failed: {e}")

        time.sleep(retry_delay)

    # fallback：直接返回原始问题，防止空结果
    return [question]


def build_subquestion_prompt(question: str) -> str:
    return f"""
你是一名法律助理，请将用户的问题拆解为 2~3 个子问题，以便逐步推理和检索。
请仅输出子问题的列表，格式如下：

示例：
问题：公司未按合同支付工资，怎么办？
子问题列表：
1. 公司未按合同支付工资是否合法？
2. 员工如何主张工资权利？
3. 有哪些法律依据支持员工维权？

现在请处理下面这个问题：
问题：{question}
子问题列表：
"""


def parse_question_list(text: str) -> List[str]:
    """
    简单解析模型返回的子问题列表（支持 1. xxx 2. xxx 或 - xxx）
    """
    lines = text.strip().splitlines()
    return [line.lstrip("1234567890.- ") for line in lines if line.strip()]

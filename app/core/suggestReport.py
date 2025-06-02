from fastapi import HTTPException, Depends
from sqlalchemy.orm import Session

from .Question import QuestionList
from .rag import _embedding,client,qdrant,collections
from ..db.suggest_report_crud import get_description_by_typeid
import os
import re
def get_k_nearest_cases(question_text: str, k: int):
    question_vector = _embedding.encode(question_text).tolist()

    collection_name = "law_templates"  # 指定单个 collection 名称
    result = qdrant.search(
        collection_name=collection_name,
        query_vector=question_vector,
        limit=k,
        with_payload=True,
    )

    all_results = []
    for item in result:
        all_results.append({
            "collection": collection_name,
            "id": item.id,
            "score": item.score,
            "payload": item.payload
        })


    return all_results


TEMPLATE_DIR = "app/data/suggestReportTemplate"

def load_template_by_typeid(typeid):
    path = os.path.join(TEMPLATE_DIR, f"law_template_{typeid}.md")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        raise ValueError(f"未找到类型为 {typeid} 的模板文件：{path}")
    except Exception as e:
        raise RuntimeError(f"读取模板失败: {str(e)}")


KNOWLEDGE_DIR = "app/data/suggestReportTemplate"

import os

def load_extra_knowledge_by_typeid(typeid: int) -> str:
    path = os.path.join(KNOWLEDGE_DIR, f"law_extra_{typeid}.md")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        raise ValueError(f"未找到法律知识补充文件：{path}")
    except UnicodeDecodeError:
        raise ValueError(f"无法解码文件，可能编码格式错误：{path}")
    except Exception as e:
        raise RuntimeError(f"读取法律补充文件失败: {str(e)}")


def build_prompt(typeid: int,question:QuestionList):
    # 1. 加载模板（作为示例）
    try:
        template_str = load_template_by_typeid(typeid)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except RuntimeError as rte:
        raise HTTPException(status_code=500, detail=str(rte))
    print("load template success")
    # 2. 把所有问题和回答拼接成结构化 prompt
    qas = "\n".join(
        [f"问题: {item.question}\n回答: {item.answer}" for item in question.items]
    )

    # 3. 构建总 Prompt
    full_prompt = (
        "请参考以下案件法律意见书模板，结合用户提供的问题与回答，填充模板中应填部分，生成一份格式规范、内容连贯、语言准确的法律意见书。\n\n"
        "注意如果模板里存在：{{ 量刑指导 }} 和 {{ 相似案例 }} 板块，这两个板块保留模板原样，不需要进行任何改动，留待之后手动填写"
        "【模板示例】\n"
        f"{template_str}\n\n"
        "【用户填写】\n"
        f"{qas}\n\n"
    )
    return full_prompt

def refactor_llm_answer(typeid: int,report:str,question:QuestionList,db: Session):
    # 1. 补充法律知识
    try:
        law_knowledge = load_extra_knowledge_by_typeid(typeid)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except RuntimeError as rte:
        raise HTTPException(status_code=500, detail=str(rte))
    report = report.replace("{{ 量刑指导 }}", law_knowledge)
    # 2. 案例推荐（向量检索）
    # user_question_text =  "\n".join(
    #     [f"问题: {item.question}\n回答: {item.answer}" for item in question.items]
    # )
    case_type = get_description_by_typeid(db,typeid)
    print("case type:",case_type)
    # final_text = f"这个案件问卷的类型是：{case_type}，以下是问卷内容和用户选择：\n\n{user_question_text}"
    final_text = f"这个案件问卷的类型是：{case_type}"
    top_cases = get_k_nearest_cases(final_text, k=3)
    case_text = "\n\n".join([re.sub(r'(\.docx|\.doc)+$', '', case["payload"].get("filename", "")) for case in top_cases])
    final_report = report.replace("{{ 相似案例 }}", case_text)

    cases = [
        {"id": case["id"],
         "title": re.sub(r'(\.docx|\.doc)+$', '', case["payload"].get("filename", ""))}
        for case in top_cases
    ]
    print("cases: ", cases)
    return final_report,cases
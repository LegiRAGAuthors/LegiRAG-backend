# from zhipuai import ZhipuAI
# import json
#
# client = ZhipuAI(api_key="12f35aceb3544d5db6c2aeb1b272ddc7.pUuHhNLhhEow5o4z")
#
# def get_reminder_task(prompt:str):
#
#     response = client.chat.completions.create(
#         model="glm-4-plus",
#         messages=[
#             {"role": "user", "content": prompt}
#         ]
#     )
#     case=response.choices[0].message.content
#
#     #根据得到的case生成待办事项
#     response = client.chat.completions.create(
#         model="glm-4-plus",
#         messages=[
#              {
#             "role": "user",
#             "content": (
#                 "请根据下面的case，返回用户需要做的所有待办事项，每个事项包含事项内容（task）和截止日期（deadline），"
#                 "结果只输出JSON数组本身，数组中每个对象的属性名和字符串值都必须用英文双引号。"
#                 "例如：[{\"task\": \"事项1\", \"deadline\": \"2024-06-01\"}, {\"task\": \"事项2\", \"deadline\": \"2024-06-10\"}]。"
#                 "不要输出任何解释或其他内容，只输出JSON数组。"
#                 "case如下：" + case
#             )
#         }
#         ]
#     )
#     #多个事情要如何拆分呢
#     tasks_text = response.choices[0].message.content
#     tasks = json.loads(tasks_text)
#     return case,tasks
#
#

from zhipuai import ZhipuAI
import json
import re

client = ZhipuAI(api_key="12f35aceb3544d5db6c2aeb1b272ddc7.pUuHhNLhhEow5o4z")

def extract_json_array(text: str):
    """
    从 LLM 返回的字符串中提取第一个 JSON 数组片段。
    """
    try:
        # 清理 ```json ... ``` 或其他 Markdown 包装
        text = text.strip().strip("```json").strip("```").strip()

        # 使用正则提取 JSON 数组
        match = re.search(r'\[\s*{.*?}\s*]', text, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            print("⚠️ 未找到有效 JSON:", repr(text))
            return []
    except Exception as e:
        print("⚠️ JSON 解析失败:", repr(text))
        return []

def get_reminder_task(prompt: str):
    # 第一次调用：获取 case
    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[{"role": "user", "content": prompt}]
    )
    case = response.choices[0].message.content

    # 第二次调用：根据 case 获取 tasks（待办事项）
    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[{
            "role": "user",
            "content": (
                "请根据下面的case，返回用户需要做的所有待办事项，每个事项包含事项内容（task）和截止日期（deadline），"
                "结果只输出JSON数组本身，数组中每个对象的属性名和字符串值都必须用英文双引号。"
                "例如：[{\"task\": \"事项1\", \"deadline\": \"2024-06-01\"}, {\"task\": \"事项2\", \"deadline\": \"2024-06-10\"}]。"
                "不要输出任何解释或其他内容，只输出JSON数组。"
                "case如下：" + case
            )
        }]
    )
    tasks_text = response.choices[0].message.content
    tasks = extract_json_array(tasks_text)
    return case, tasks

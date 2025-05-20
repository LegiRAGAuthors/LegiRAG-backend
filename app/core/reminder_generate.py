from zhipuai import ZhipuAI
import json

client = ZhipuAI(api_key="d5a1b22f8d1846a680c0eaad982904da.pH397fS3z5A1H1gO")

def get_reminder_task(prompt:str):
     
    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    case=response.choices[0].message.content

    #根据得到的case生成待办事项
    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[
             {
            "role": "user",
            "content": (
                "请根据下面的case，返回用户需要做的所有待办事项，每个事项包含事项内容（task）和截止日期（deadline），"
                "结果只输出JSON数组本身，数组中每个对象的属性名和字符串值都必须用英文双引号。"
                "例如：[{\"task\": \"事项1\", \"deadline\": \"2024-06-01\"}, {\"task\": \"事项2\", \"deadline\": \"2024-06-10\"}]。"
                "不要输出任何解释或其他内容，只输出JSON数组。"
                "case如下：" + case
            )
        }
        ]
    )
    #多个事情要如何拆分呢
    tasks_text = response.choices[0].message.content
    tasks = json.loads(tasks_text)
    return case,tasks
    


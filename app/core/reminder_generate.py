from zhipuai import ZhipuAI
import json

client = ZhipuAI(api_key="323c7e86733143dcaae9074667612fa6.2YV3uQFpei2PkrkZ")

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
                "请根据下面的case，返回用户需要做的所有待办事项，每个事项包含事项内容和截止日期（deadline），"
                "结果用JSON数组格式输出，只输出数组本身，不要其他内容。请严格用双引号返回标准JSON。"
                "例如：[{'task': '事项1', 'deadline': '2024-06-01'}, {'task': '事项2', 'deadline': '2024-06-10'}]。"
                "case如下：" + case
            )
        }
        ]
    )
    #多个事情要如何拆分呢
    tasks_text = response.choices[0].message.content
    tasks = json.loads(tasks_text)
    return case,tasks
    


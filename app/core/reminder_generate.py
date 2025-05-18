from zhipuai import ZhipuAI

client = ZhipuAI(api_key="323c7e86733143dcaae9074667612fa6.2YV3uQFpei2PkrkZ")

def get_reminder_task(prompt:str):
     
    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[
            {"role": "user", "content": prompt}
        ],
        stream=True
    )
    case=response.choices[0].message.content

    #根据得到的case生成待办事项
    response = client.chat.completions.create(
        model="glm-4-plus",
        messages=[
            {"role": "user", "content": "根据我下面给出的case，回答用户需要做哪些事情："+case}
        ],
        stream=True
    )
    #多个事情要如何拆分呢
    #TODO


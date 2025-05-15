

# Rag 应用

本项目旨在结合RAG（Retrieval-Augmented Generation）技术，提升大模型在法律领域的准确性与可靠性。项目采用 ChromaDB 构建向量数据库，提供高效的检索能力，并以智谱 AI 作为基础大模型。通过检索相关法律条款与材料，生成针对性的提示词（prompt），以引导大模型输出更符合法律应用场景的优质结果。



## 目录

- [上手指南](#上手指南)
  - [开发前的配置要求](#开发前的配置要求)
  - [安装步骤](#安装步骤)
- [文件目录说明](#文件目录说明)
- [开发框架](#开发框架)
- [部署](#部署)
- [使用到的框架](#使用到的框架)
- [版本控制](#版本控制)

### 上手指南

<!-- 请将所有链接中的“shaojintian/Best_README_template”改为“your_github_name/your_repository” -->

请将app/core/rag.py 中的"client"替换为"your_client";将"chroma_client"替换为"your_chroma_client"。
具体来说，需要将大模型的client替换为你自己的API key，将向量数据库的连接端口替换为你运行向量数据库的host和port。 


###### 开发前的配置要求
参照requirements.txt

###### **安装步骤**

1. 获得免费的API key： [https://bigmodel.cn/dev/activities/free/glm-4-flash](https://bigmodel.cn/dev/activities/free/glm-4-flash)

2. 下载仓库

```sh
//使用HTTP
git clone http://172.29.4.49/2025seiii-102-IterateX/iterate2_rag_backend.git
//使用SSH
git clone ssh://git@172.29.4.49:8888/2025seiii-102-IterateX/iterate2_rag_backend.git
```

3. 按照知识数据库的README部署好知识数据库：

```
http://172.29.4.49/2025seiii-102-IterateX/iterate2_rag_backend_vector_db1.git
```

4. 修改`./core/rag.py`，根据你的apikey替换此处的apikey（因为该apiKey可能已被开发者删除），根据你自己的知识数据库的部署方式（直接在本地/使用容器）来选择chroma_clientd的初始化方式

```
client = ZhipuAI(api_key="323c7e86733143dcaae9074667612fa6.2YV3uQFpei2PkrkZ")
#chroma_client = chromadb.HttpClient(host="localhost", port=8001)
chroma_client = chromadb.HttpClient(host="10.52.50.37", port=8001)
#chroma_client = chromadb.HttpClient(host="host.docker.internal", port=8001)
```



### 文件目录说明

```
filetree
|   .env
|   .gitignore
|   .gitlab-ci.yml
|   docker-compose.yml
|   Dockerfile
|   README.md
|   requirements.txt
|
+---app
|   |   main.py
|   |   __init__.py
|   |
|   +---api
|   |   |   chats.py
|   |   |   login.py
|   |   |   RagApi.py
|   |   |   __init__.py
|   |
|   +---core
|   |   |   rag.py
|   |   |   security.py
|   |   |   __init__.py
|   |
|   +---db
|   |   |   chat_crud.py
|   |   |   session.py
|   |   |   user_crud.py
|   |   |   __init__.py
|   |   |
|   |
|   +---models
|   |   |   ChatModel.py
|   |   |   QAPairModel.py
|   |   |   UserModel.py
|   |   |   __init__.py
|   |
|   +---schemas
|   |   |   chat.py
|   |   |   token.py
|   |   |   user.py
|   |   |   __init__.py
|
\---tests
    |   test_chats.py
    |   test_chats_report.html
    |   test_rag.py
    |   test_rag_report.html
    |   test_user.py
    |   test_user_report.html
    |   __init__.py
    |
    +---core
    |   |   test_rag.py
    |   |   test_rag_report.html
    |   |   test_security.py
    |   |   test_security_report.html
    |   |   __init__.py
    |   |
    |   +---assets
    |   |       style.css
    |
    +---db
    |   |   test_chat_crud.py
    |   |   test_chat_crud_report.html
    |   |   test_user_crud.py
    |   |   test_user_crud_report.html
    |   |   __init__.py
  

```
### 开发框架
本项目整体采用模块化分层结构，主要分为应用接口层（api）、核心逻辑层（core）、数据访问层（db）、数据模型层（models）、数据交换层（schemas）及测试模块（tests）。各层职责清晰，易于维护与扩展。关键运行入口为 app/main.py，容器化部署由 Dockerfile 和 docker-compose.yml 支持，依赖管理通过 requirements.txt 统一控制。
-  **应用接口层（api）**：该层主要负责对外提供API接口，处理所有用户请求和响应。每个文件实现一个功能模块的接口，确保前端与后端的通信。
- **核心逻辑层（core）**：核心逻辑层包含了应用的核心业务逻辑，主要负责实现应用的核心功能，如模型推理、安全认证等
- **数据访问层（db）**：数据访问层负责与数据库进行交互，执行增删改查（CRUD）操作，确保数据的存取操作与数据库结构的解
- **数据模型层（models）**：数据模型层定义了应用的数据结构和模型，采用 ORM（对象关系映射）技术将数据库表映射为 Python 类，确保数据和数据库之间的无缝对接
- **数据交换层（schemas）**：数据交换层负责定义输入输出的数据结构（Schema），主要利用 Pydantic 进行数据验证和序列化，确保前后端数据交换的正确性。
- **测试模块（tests）**：测试模块用于编写单元测试、集成测试等，确保各个模块的功能正确且符合预期，保障项目的稳定性。

### 部署

```
pip install -r requirements.txt
python -m app.main
```

### 使用到的框架

- [FastAPI](https://fastapi.tiangolo.com/)
- [Pytest](https://docs.pytest.org)
- [ChromaDB](https://docs.trychroma.com/docs/overview/introduction)

### 版本控制

该项目使用Git进行版本管理。您可以在repository参看当前可用版本。




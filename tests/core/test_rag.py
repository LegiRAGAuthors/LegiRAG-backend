"""
pytest tests/db/test_chat_crud.py
如果想要生成html
pytest tests/db/test_chat_crud.py --html=./tests/db/test_chat_crud_report.html
--------
rag.py 文件加载时已经初始化了 collection = chroma_client.get_collection(...)，这个 collection 是在 module scope 里初始化的，mock 不会替换它
延迟初始化可以解决这个问题或者在测试中重新 patch rag.collection，但不会影响后端真正运行
"""

from unittest.mock import patch, MagicMock
import app.core.rag as rag_module  # 关键：导入模块对象，手动 patch 变量

@patch("app.core.rag.client")
@patch("app.core.rag.chroma_client")
@patch("app.core.rag._embedding")
def test_get_rag_answer_stream(mock_embedding, mock_chroma_client, mock_client):
    # 1. 模拟嵌入输出
    mock_embedding.return_value = {'text_embedding': [[0.1] * 768]}

    # 2. 构造主集合 mock collection 和 query 返回值
    mock_collection = MagicMock()
    mock_collection.query.return_value = {
        'documents': [['doc_id_1', 'doc_id_2', 'doc_id_3']]  # 注意是二维数组
    }

    # 3. 替换掉 rag.py 中初始化的 collection 和 documents（避免使用真实数据库）
    rag_module.collection = mock_collection
    rag_module.documents = {
        'doc_id_1': 'law_1',
        'doc_id_2': 'law_2',
        'doc_id_3': 'law_3'
    }

    # 4. 子集合的 get_collection 和 query 结果
    def side_effect_get_collection(name):
        sub_collection = MagicMock()
        sub_collection.query.return_value = {
            'documents': [[f"{name}_doc1", f"{name}_doc2"]]
        }
        return sub_collection

    mock_chroma_client.get_collection.side_effect = side_effect_get_collection

    # 5. 模拟流式输出
    mock_stream_response = iter([{"choices": [{"delta": {"content": "hello"}}]}])
    mock_client.chat.completions.create.return_value = mock_stream_response

    # 6. 测试目标函数
    question = "什么是民法典？"
    prompt, doc_names, stream, formatted_prompt = rag_module.get_rag_answer_stream(question)

    # 7. 断言与调试信息
    print("doc_names:", doc_names)
    print("formatted_prompt:\n", formatted_prompt)

    assert question in prompt
    assert isinstance(doc_names, list)
    assert doc_names == ['law_1', 'law_2', 'law_3']  # 验证返回的文档名正确

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# 测试 RAG 问答
def test_rag_question():
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        data={"username": "testuser", "password": "password"}
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    question_data = {"question": "15岁少年性侵判多少年？"}
    response = requests.post(
        f"{BASE_URL}/rag/answer",
        json=question_data,
        headers=headers
    )
    assert response.status_code == 200
    response_data = response.json()
    assert "answer" in response_data
    print(f"Response: {response_data['answer']}")
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

#测试用户注册
def test_register_user():
    response = requests.post(
        f"{BASE_URL}/users/register",
        json={"username": "testuser", "email": "test@example.com", "password": "password"}
    )
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

# 测试获取当前用户的聊天记录
def test_get_user_chats():
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        data={"username": "testuser", "password": "password"}
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/chats/me",
        headers=headers
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)

# 测试新建聊天记录
def test_create_chat():
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        data={"username": "testuser", "password": "password"}
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{BASE_URL}/chats/new",
        headers=headers
    )
    assert response.status_code == 200
    assert "id" in response.json()

# # 测试添加问答对
# def test_add_qa_to_chat():
#     login_response = requests.post(
#         f"{BASE_URL}/users/login",
#         data={"username": "testuser", "password": "password"}
#     )
#     token = login_response.json()["access_token"]
#     headers = {"Authorization": f"Bearer {token}"}
#     chat_response = requests.post(
#         f"{BASE_URL}/chats/new",
#         headers=headers
#     )
#     chat_id = chat_response.json()["id"]
#     qa_data = {"question": "What is AI?", "answer": "AI is awesome."}
#     response = requests.post(
#         f"{BASE_URL}/chats/{chat_id}/qa",
#         json=qa_data,
#         headers=headers
#     )
#     assert response.status_code == 200
#     assert "id" in response.json()

# 测试获取问答对
def test_get_qa_pairs():
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        data={"username": "testuser", "password": "password"}
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    chat_response = requests.post(
        f"{BASE_URL}/chats/new",
        headers=headers
    )
    chat_id = chat_response.json()["id"]
    qa_data = {"question": "What is AI?", "answer": "AI is awesome."}
    requests.post(
        f"{BASE_URL}/chats/{chat_id}/qa",
        json=qa_data,
        headers=headers
    )
    response = requests.get(
        f"{BASE_URL}/chats/{chat_id}/qa",
        headers=headers
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)

# 测试删除聊天记录
def test_delete_chat():
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        data={"username": "testuser", "password": "password"}
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    chat_response = requests.post(
        f"{BASE_URL}/chats/new",
        headers=headers
    )
    chat_id = chat_response.json()["id"]
    response = requests.delete(
        f"{BASE_URL}/chats/{chat_id}",
        headers=headers
    )
    assert response.status_code == 204

# 测试更新聊天记录描述
def test_update_chat_description():
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        data={"username": "testuser", "password": "password"}
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    chat_response = requests.post(
        f"{BASE_URL}/chats/new",
        headers=headers
    )
    chat_id = chat_response.json()["id"]
    description_data = {"description": "New description"}
    response = requests.patch(
        f"{BASE_URL}/chats/{chat_id}/description",
        json=description_data,
        headers=headers
    )
    assert response.status_code == 200
    assert response.json()["description"] == "New description"
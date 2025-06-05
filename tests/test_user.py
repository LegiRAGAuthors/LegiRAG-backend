import pytest
import requests
import os
BASE_URL = os.getenv("BASE_URL", "http://host.docker.internal:8000")


# 测试用户注册
def test_register_user():
    response = requests.post(
        f"{BASE_URL}/users/register",
        json={"username": "testuser", "email": "test@example.com", "password": "password"}
    )
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

# 测试用户登录
def test_login_user():
    response = requests.post(
        f"{BASE_URL}/users/login",
        data={"username": "testuser", "password": "password"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

# 测试刷新令牌
def test_refresh_token():
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        data={"username": "testuser", "password": "password"}
    )
    refresh_token = login_response.json()["refresh_token"]
    response = requests.post(
        f"{BASE_URL}/users/refresh",
        json={"refresh_token": refresh_token}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
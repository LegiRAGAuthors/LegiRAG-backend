"""
pytest tests/core/test_security.py
或者
pytest tests/core/test_security.py --html=./tests/core/test_security_report.html
"""
import pytest
from datetime import timedelta
from app.core import security
from app.models import UserModel
from unittest.mock import MagicMock, patch
import jwt
import asyncio

def asyncio_run(coro):
    return asyncio.get_event_loop().run_until_complete(coro)

def test_get_password_hash_and_verify_password():
    password = "secret123"
    hashed = security.get_password_hash(password)
    assert security.verify_password(password, hashed)
    assert not security.verify_password("wrongpass", hashed)


def test_create_access_token():
    data = {"sub": "testuser"}
    token = security.create_access_token(data)
    decoded = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
    assert decoded["sub"] == "testuser"
    assert "exp" in decoded


@patch("app.core.security.get_user_by_username")
def test_authenticate_user_valid(mock_get_user):
    mock_user = UserModel(username="test", hashed_password=security.get_password_hash("pass123"))
    mock_get_user.return_value = mock_user

    db = MagicMock()
    user = security.authenticate_user(db, "test", "pass123")
    assert user == mock_user


@patch("app.core.security.get_user_by_username")
def test_authenticate_user_invalid_password(mock_get_user):
    mock_user = UserModel(username="test", hashed_password=security.get_password_hash("pass123"))
    mock_get_user.return_value = mock_user

    db = MagicMock()
    user = security.authenticate_user(db, "test", "wrongpass")
    assert user is False


@patch("app.core.security.get_user_by_username")
def test_verify_refresh_token_valid(mock_get_user):
    # 1. 生成一个合法 token
    token = jwt.encode({"sub": "mockuser"}, security.SECRET_KEY, algorithm=security.ALGORITHM)
    mock_user = UserModel(username="mockuser", hashed_password="x")
    mock_get_user.return_value = mock_user

    db = MagicMock()
    result = security.verify_refresh_token(token, db)
    assert result == mock_user


@patch("app.core.security.get_user_by_username")
def test_verify_refresh_token_invalid(mock_get_user):
    # 无法解码的 token
    token = "invalid.token.value"
    mock_get_user.return_value = None

    db = MagicMock()
    with pytest.raises(Exception):
        security.verify_refresh_token(token, db)


@patch("app.core.security.get_user_by_username")
def test_get_current_user_valid_token(mock_get_user):
    token = jwt.encode({"sub": "mockuser"}, security.SECRET_KEY, algorithm=security.ALGORITHM)
    mock_user = UserModel(username="mockuser", hashed_password="x")
    mock_get_user.return_value = mock_user

    db = MagicMock()

    # 直接调用 get_current_user 的内部逻辑模拟异步调用
    result = asyncio_run(security.get_current_user(token, db))
    assert result == mock_user


@patch("app.core.security.get_user_by_username")
def test_get_current_active_user_disabled_user(mock_get_user):
    mock_user = UserModel(username="mockuser", disabled=True)
    mock_get_user.return_value = mock_user

    with pytest.raises(Exception):
        pytest.run(asyncio_run(security.get_current_active_user(mock_user)))

"""
pytest tests/db/test_user_crud.py
或者
pytest tests/db/test_user_crud.py  --html=./tests/db/test_user_crud_report.html
"""
import pytest
from unittest.mock import MagicMock
from app.db import create_user, get_user_by_username
from app.models import UserModel


def make_fake_user():
    return UserModel(
        id=1,
        username="testuser",
        email="test@example.com",
        hashed_password="hashedpwd",
        disabled=False
    )


@pytest.fixture
def mock_db():
    return MagicMock()


def test_create_user_calls_db_methods(mock_db):
    fake_user = make_fake_user()

    result = create_user(mock_db, fake_user)

    mock_db.add.assert_called_once_with(fake_user)
    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once_with(fake_user)
    assert result == fake_user


def test_get_user_by_username_returns_user(mock_db):
    fake_user = make_fake_user()

    # 模拟 db.query(UserModel).filter(...).first() 返回用户
    mock_query = mock_db.query.return_value
    mock_filter = mock_query.filter.return_value
    mock_filter.first.return_value = fake_user

    result = get_user_by_username(mock_db, "testuser")

    mock_db.query.assert_called_once_with(UserModel)
    mock_query.filter.assert_called_once()
    mock_filter.first.assert_called_once()
    assert result == fake_user


def test_get_user_by_username_returns_none(mock_db):
    mock_filter = mock_db.query.return_value.filter.return_value
    mock_filter.first.return_value = None

    result = get_user_by_username(mock_db, "nonexistent")
    assert result is None

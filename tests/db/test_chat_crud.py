"""
pytest tests/db/test_chat_crud.py
如果想要生成html
pytest tests/db/test_chat_crud.py --html=./tests/db/test_chat_crud_report.html

"""
import pytest
from unittest.mock import MagicMock
from datetime import datetime
from app.models import ChatModel, QAPairModel
from app.db.chat_crud import create_chat, create_qa


@pytest.fixture
def mock_db():
    return MagicMock()


def make_fake_chat():
    return ChatModel(
        id=1,
        user_id=1,
        created_at=datetime.utcnow(),
        description="Test Chat",
        qa_pairs=[]
    )


def make_fake_qa():
    return QAPairModel(
        id=1,
        chat_id=1,
        question="What is RAG?",
        answer="Retrieval-Augmented Generation",
        reference="https://example.com"
    )


def test_create_chat_success(mock_db):
    fake_chat = make_fake_chat()

    result = create_chat(mock_db, fake_chat)

    mock_db.add.assert_called_once_with(fake_chat)
    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once_with(fake_chat)
    assert result == fake_chat


def test_create_qa_success(mock_db):
    fake_qa = make_fake_qa()

    result = create_qa(mock_db, fake_qa)

    mock_db.add.assert_called_once_with(fake_qa)
    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once_with(fake_qa)
    assert result == fake_qa

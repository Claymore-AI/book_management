import pytest
from datetime import datetime
from httpx import AsyncClient, ASGITransport
from unittest.mock import MagicMock, AsyncMock

from app.core.security import create_access_token, hash_password


@pytest.fixture
def sample_author_orm():
    a = MagicMock()
    a.id = 1
    a.name = "George Orwell"
    a.bio = None
    a.created_at = datetime(2024, 1, 1)
    return a


@pytest.fixture
def sample_book_orm(sample_author_orm):
    b = MagicMock()
    b.id = 1
    b.title = "1984"
    b.genre = "Fiction"
    b.published_year = 1949
    b.description = "Dystopian novel"
    b.isbn = None
    b.author_id = 1
    b.author = sample_author_orm
    b.created_at = datetime(2024, 1, 1)
    b.updated_at = datetime(2024, 1, 1)
    return b


@pytest.fixture
def sample_user_orm():
    u = MagicMock()
    u.id = 1
    u.username = "testuser"
    u.email = "test@example.com"
    u.hashed_password = hash_password("password123")
    u.is_active = True
    u.created_at = datetime(2024, 1, 1)
    return u


@pytest.fixture
def auth_token():
    return create_access_token({"sub": "1", "username": "testuser"})


@pytest.fixture
def auth_headers(auth_token):
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
async def client():
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c

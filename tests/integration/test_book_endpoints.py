import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime
from httpx import AsyncClient, ASGITransport


AUTHOR = {"id": 1, "name": "George Orwell", "bio": None, "created_at": datetime(2024, 1, 1)}
BOOK = {
    "id": 1, "title": "1984", "genre": "Fiction", "published_year": 1949,
    "description": None, "isbn": None, "author": AUTHOR,
    "created_at": datetime(2024, 1, 1), "updated_at": datetime(2024, 1, 1),
}
USER = {"id": 1, "username": "testuser", "email": "t@t.com",
        "is_active": True, "created_at": datetime(2024, 1, 1)}
TOKEN = {"access_token": "fake.token", "token_type": "bearer"}
LIST = {"items": [BOOK], "total": 1, "page": 1, "page_size": 10, "total_pages": 1}


def _mock_svc():
    svc = MagicMock()
    svc.list_books = AsyncMock(return_value=LIST)
    svc.get_book = AsyncMock(return_value=BOOK)
    svc.create_book = AsyncMock(return_value=BOOK)
    svc.update_book = AsyncMock(return_value=BOOK)
    svc.delete_book = AsyncMock(return_value=None)
    svc.bulk_import = AsyncMock(return_value={"total_processed": 0, "successful": 0, "failed": 0, "errors": []})
    svc.get_recommendations = AsyncMock(return_value={"by_genre": [], "by_author": []})
    svc.export_books = AsyncMock(return_value=b"[]")
    svc.register_user = AsyncMock(return_value=USER)
    svc.login_user = AsyncMock(return_value=TOKEN)
    svc.get_user_by_id = AsyncMock(return_value=MagicMock(is_active=True))
    return svc


def _client(svc):
    from app.main import app
    from app.api.v1.dependencies import get_orchestration_service
    app.dependency_overrides[get_orchestration_service] = lambda: svc
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


@pytest.mark.asyncio
class TestPublicBookEndpoints:

    async def test_health(self):
        from app.main import app
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            r = await c.get("/health")
        assert r.status_code == 200

    async def test_list_books(self):
        svc = _mock_svc()
        async with _client(svc) as c:
            r = await c.get("/api/v1/books")
        assert r.status_code == 200
        svc.list_books.assert_called_once()

    async def test_get_book(self):
        svc = _mock_svc()
        async with _client(svc) as c:
            r = await c.get("/api/v1/books/1")
        assert r.status_code == 200

    async def test_get_book_not_found(self):
        from app.core.exceptions import BookNotFoundError
        svc = _mock_svc()
        svc.get_book = AsyncMock(side_effect=BookNotFoundError(999))
        async with _client(svc) as c:
            r = await c.get("/api/v1/books/999")
        assert r.status_code == 404

    async def test_recommendations(self):
        svc = _mock_svc()
        async with _client(svc) as c:
            r = await c.get("/api/v1/books/1/recommendations")
        assert r.status_code == 200

    async def test_export_json(self):
        svc = _mock_svc()
        async with _client(svc) as c:
            r = await c.get("/api/v1/books/export?fmt=json")
        assert r.status_code == 200

    async def test_invalid_sort_rejected(self):
        svc = _mock_svc()
        async with _client(svc) as c:
            r = await c.get("/api/v1/books?sort_by=hack")
        assert r.status_code == 422


@pytest.mark.asyncio
class TestProtectedBookEndpoints:

    async def test_create_requires_auth(self):
        svc = _mock_svc()
        async with _client(svc) as c:
            r = await c.post("/api/v1/books", json={
                "title": "1984", "author_name": "Orwell",
                "genre": "Fiction", "published_year": 1949,
            })
        assert r.status_code == 403

    async def test_create_with_auth(self, auth_headers):
        from app.api.v1.dependencies import get_current_user
        from app.main import app
        svc = _mock_svc()
        app.dependency_overrides[get_current_user] = lambda: USER
        async with _client(svc) as c:
            r = await c.post("/api/v1/books", json={
                "title": "1984", "author_name": "Orwell",
                "genre": "Fiction", "published_year": 1949,
            }, headers=auth_headers)
        app.dependency_overrides.pop(get_current_user, None)
        assert r.status_code == 201

    async def test_delete_requires_auth(self):
        svc = _mock_svc()
        async with _client(svc) as c:
            r = await c.delete("/api/v1/books/1")
        assert r.status_code == 403

    async def test_update_requires_auth(self):
        svc = _mock_svc()
        async with _client(svc) as c:
            r = await c.patch("/api/v1/books/1", json={"title": "New"})
        assert r.status_code == 403


@pytest.mark.asyncio
class TestAuthEndpoints:

    async def test_register(self):
        svc = _mock_svc()
        async with _client(svc) as c:
            r = await c.post("/api/v1/auth/register", json={
                "username": "newuser", "email": "new@x.com", "password": "password123"
            })
        assert r.status_code == 201

    async def test_register_duplicate_returns_409(self):
        from app.core.exceptions import DuplicateUserError
        svc = _mock_svc()
        svc.register_user = AsyncMock(side_effect=DuplicateUserError("newuser"))
        async with _client(svc) as c:
            r = await c.post("/api/v1/auth/register", json={
                "username": "newuser", "email": "new@x.com", "password": "password123"
            })
        assert r.status_code == 409

    async def test_login(self):
        svc = _mock_svc()
        async with _client(svc) as c:
            r = await c.post("/api/v1/auth/login", json={
                "username": "testuser", "password": "password123"
            })
        assert r.status_code == 200
        assert "access_token" in r.json()

    async def test_login_bad_creds_returns_401(self):
        from app.core.exceptions import InvalidCredentialsError
        svc = _mock_svc()
        svc.login_user = AsyncMock(side_effect=InvalidCredentialsError())
        async with _client(svc) as c:
            r = await c.post("/api/v1/auth/login", json={
                "username": "x", "password": "y"
            })
        assert r.status_code == 401


@pytest.mark.asyncio
class TestSchemaValidationViaAPI:

    async def test_invalid_genre(self, auth_headers):
        from app.api.v1.dependencies import get_current_user
        from app.main import app
        svc = _mock_svc()
        app.dependency_overrides[get_current_user] = lambda: USER
        async with _client(svc) as c:
            r = await c.post("/api/v1/books", json={
                "title": "X", "author_name": "A",
                "genre": "Cooking", "published_year": 2000,
            }, headers=auth_headers)
        app.dependency_overrides.pop(get_current_user, None)
        assert r.status_code == 422

    async def test_future_year(self, auth_headers):
        from app.api.v1.dependencies import get_current_user
        from app.main import app
        svc = _mock_svc()
        app.dependency_overrides[get_current_user] = lambda: USER
        async with _client(svc) as c:
            r = await c.post("/api/v1/books", json={
                "title": "X", "author_name": "A",
                "genre": "Fiction", "published_year": 3000,
            }, headers=auth_headers)
        app.dependency_overrides.pop(get_current_user, None)
        assert r.status_code == 422

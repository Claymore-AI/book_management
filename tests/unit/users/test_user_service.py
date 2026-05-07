import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from app.services.users.user_service import UserService
from app.schemas.user import UserCreate
from app.core.security import hash_password
from app.core.exceptions import DuplicateUserError, InvalidCredentialsError


def _make_user():
    u = MagicMock()
    u.id = 1
    u.username = "alice"
    u.email = "alice@example.com"
    u.hashed_password = hash_password("secret123")
    u.is_active = True
    u.created_at = datetime(2024, 1, 1)
    return u


@pytest.fixture
def user_repo():
    r = AsyncMock()
    r.exists = AsyncMock(return_value=False)
    r.create = AsyncMock(return_value=_make_user())
    r.get_by_username = AsyncMock(return_value=_make_user())
    r.get_by_id = AsyncMock(return_value=_make_user())
    return r


@pytest.fixture
def svc(user_repo):
    return UserService(user_repo=user_repo)


class TestRegister:
    @pytest.mark.asyncio
    async def test_success(self, svc):
        result = await svc.register(
            UserCreate(username="alice", email="alice@example.com", password="secret123")
        )
        assert result.username == "alice"

    @pytest.mark.asyncio
    async def test_raises_on_duplicate(self, svc, user_repo):
        user_repo.exists.return_value = True
        with pytest.raises(DuplicateUserError):
            await svc.register(
                UserCreate(username="alice", email="alice@example.com", password="secret123")
            )


class TestLogin:
    @pytest.mark.asyncio
    async def test_success_returns_token(self, svc):
        result = await svc.login("alice", "secret123")
        assert result.access_token
        assert result.token_type == "bearer"

    @pytest.mark.asyncio
    async def test_wrong_password_raises(self, svc):
        with pytest.raises(InvalidCredentialsError):
            await svc.login("alice", "wrongpassword")

    @pytest.mark.asyncio
    async def test_user_not_found_raises(self, svc, user_repo):
        user_repo.get_by_username.return_value = None
        with pytest.raises(InvalidCredentialsError):
            await svc.login("nobody", "password")

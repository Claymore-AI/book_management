from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.services.users.interfaces.user_repository_interface import IUserRepository
from app.services.users.queries.user_query import (
    build_user_by_username,
    build_user_by_id,
    build_user_exists,
)


class UserRepository(IUserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, username: str, email: str, hashed_password: str) -> User:
        user = User(username=username, email=email, hashed_password=hashed_password)
        self._session.add(user)
        await self._session.flush()
        await self._session.refresh(user)
        return user

    async def get_by_username(self, username: str) -> Optional[User]:
        result = await self._session.execute(build_user_by_username(username))
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: int) -> Optional[User]:
        result = await self._session.execute(build_user_by_id(user_id))
        return result.scalar_one_or_none()

    async def exists(self, username: str, email: str) -> bool:
        result = await self._session.execute(build_user_exists(username, email))
        return result.scalar_one_or_none() is not None

from abc import ABC, abstractmethod
from typing import Optional

from app.models.user import User


class IUserRepository(ABC):

    @abstractmethod
    async def create(self, username: str, email: str, hashed_password: str) -> User:
        ...

    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[User]:
        ...

    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[User]:
        ...

    @abstractmethod
    async def exists(self, username: str, email: str) -> bool:
        ...

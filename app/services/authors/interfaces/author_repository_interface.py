from abc import ABC, abstractmethod
from typing import Optional

from app.models.author import Author


class IAuthorRepository(ABC):

    @abstractmethod
    async def get_or_create(self, name: str, bio: Optional[str] = None) -> Author:
        ...

    @abstractmethod
    async def get_by_id(self, author_id: int) -> Optional[Author]:
        ...

    @abstractmethod
    async def get_by_name(self, name: str) -> Optional[Author]:
        ...

    @abstractmethod
    async def get_all(self) -> list[Author]:
        ...

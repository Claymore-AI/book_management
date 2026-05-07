from abc import ABC, abstractmethod
from typing import Optional

from app.models.book import Book
from app.schemas.book import BookCreate, BookFilter


class IBookRepository(ABC):

    @abstractmethod
    async def create(self, title: str, author_id: int, genre: str,
                     published_year: int, description: Optional[str],
                     isbn: Optional[str]) -> Book:
        ...

    @abstractmethod
    async def get_by_id(self, book_id: int) -> Optional[Book]:
        ...

    @abstractmethod
    async def get_many(self, filters: BookFilter) -> tuple[list[Book], int]:
        ...

    @abstractmethod
    async def update(self, book: Book, **kwargs) -> Book:
        ...

    @abstractmethod
    async def delete(self, book: Book) -> None:
        ...

    @abstractmethod
    async def exists(self, title: str, author_id: int) -> bool:
        ...

    @abstractmethod
    async def get_by_genre(self, genre: str, exclude_id: int, limit: int) -> list[Book]:
        ...

    @abstractmethod
    async def get_by_author(self, author_id: int, exclude_id: int, limit: int) -> list[Book]:
        ...

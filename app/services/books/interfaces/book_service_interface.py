from abc import ABC, abstractmethod

from app.schemas.book import (
    BookCreate, BookUpdate, BookFilter,
    BookListResponse, BookResponse,
    BulkImportResult, RecommendationResponse,
)


class IBookService(ABC):

    @abstractmethod
    async def create_book(self, data: BookCreate) -> BookResponse:
        ...

    @abstractmethod
    async def get_book(self, book_id: int) -> BookResponse:
        ...

    @abstractmethod
    async def list_books(self, filters: BookFilter) -> BookListResponse:
        ...

    @abstractmethod
    async def update_book(self, book_id: int, data: BookUpdate) -> BookResponse:
        ...

    @abstractmethod
    async def delete_book(self, book_id: int) -> None:
        ...

    @abstractmethod
    async def bulk_import(self, records: list[dict]) -> BulkImportResult:
        ...

    @abstractmethod
    async def get_recommendations(self, book_id: int, limit: int) -> RecommendationResponse:
        ...

    @abstractmethod
    async def export_books(self, filters: BookFilter, fmt: str) -> bytes:
        ...

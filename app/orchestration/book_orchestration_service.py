from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionFactory
from app.schemas.book import (
    BookCreate, BookUpdate, BookFilter,
    BookListResponse, BookResponse,
    BulkImportResult, RecommendationResponse,
)
from app.schemas.user import UserCreate, UserResponse, TokenResponse
from app.services.books.book_service import BookService
from app.services.books.repositories.book_repository import BookRepository
from app.services.authors.repositories.author_repository import AuthorRepository
from app.services.users.user_service import UserService
from app.services.users.repositories.user_repository import UserRepository


class BookOrchestrationService:

    def _make_book_service(self, session: AsyncSession) -> BookService:
        return BookService(
            book_repo=BookRepository(session),
            author_repo=AuthorRepository(session),
        )

    def _make_user_service(self, session: AsyncSession) -> UserService:
        return UserService(user_repo=UserRepository(session))


    async def create_book(self, data: BookCreate) -> BookResponse:
        async with AsyncSessionFactory() as session:
            async with session.begin():
                return await self._make_book_service(session).create_book(data)

    async def get_book(self, book_id: int) -> BookResponse:
        async with AsyncSessionFactory() as session:
            return await self._make_book_service(session).get_book(book_id)

    async def list_books(self, filters: BookFilter) -> BookListResponse:
        async with AsyncSessionFactory() as session:
            return await self._make_book_service(session).list_books(filters)

    async def update_book(self, book_id: int, data: BookUpdate) -> BookResponse:
        async with AsyncSessionFactory() as session:
            async with session.begin():
                return await self._make_book_service(session).update_book(book_id, data)

    async def delete_book(self, book_id: int) -> None:
        async with AsyncSessionFactory() as session:
            async with session.begin():
                await self._make_book_service(session).delete_book(book_id)

    async def bulk_import(self, records: list[dict]) -> BulkImportResult:
        async with AsyncSessionFactory() as session:
            async with session.begin():
                return await self._make_book_service(session).bulk_import(records)

    async def get_recommendations(self, book_id: int, limit: int = 5) -> RecommendationResponse:
        async with AsyncSessionFactory() as session:
            return await self._make_book_service(session).get_recommendations(book_id, limit)

    async def export_books(self, filters: BookFilter, fmt: str) -> bytes:
        async with AsyncSessionFactory() as session:
            return await self._make_book_service(session).export_books(filters, fmt)

    async def register_user(self, data: UserCreate) -> UserResponse:
        async with AsyncSessionFactory() as session:
            async with session.begin():
                return await self._make_user_service(session).register(data)

    async def login_user(self, username: str, password: str) -> TokenResponse:
        async with AsyncSessionFactory() as session:
            return await self._make_user_service(session).login(username, password)

    async def get_user_by_id(self, user_id: int):
        async with AsyncSessionFactory() as session:
            return await self._make_user_service(session).get_by_id(user_id)


orchestration_service = BookOrchestrationService()

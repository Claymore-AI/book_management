from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.book import Book
from app.schemas.book import BookFilter
from app.services.books.interfaces.book_repository_interface import IBookRepository
from app.services.books.queries.book_query import (
    build_book_select,
    apply_filters,
    apply_sorting,
    apply_pagination,
    build_count_query,
    build_recommendations_by_genre,
    build_recommendations_by_author,
    build_exists_query,
)


class BookRepository(IBookRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        title: str,
        author_id: int,
        genre: str,
        published_year: int,
        description: Optional[str],
        isbn: Optional[str],
    ) -> Book:
        book = Book(
            title=title,
            author_id=author_id,
            genre=genre,
            published_year=published_year,
            description=description,
            isbn=isbn,
        )
        self._session.add(book)
        await self._session.flush()
        await self._session.refresh(book)
        return book

    async def get_by_id(self, book_id: int) -> Optional[Book]:
        stmt = build_book_select().where(Book.id == book_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_many(self, filters: BookFilter) -> tuple[list[Book], int]:
        base = build_book_select()
        base = apply_filters(base, filters)

        count_stmt = build_count_query(filters)
        total: int = (await self._session.execute(count_stmt)).scalar_one()

        stmt = apply_sorting(base, filters)
        stmt = apply_pagination(stmt, filters)
        result = await self._session.execute(stmt)
        return list(result.scalars().all()), total

    async def update(self, book: Book, **kwargs) -> Book:
        for key, value in kwargs.items():
            setattr(book, key, value)
        await self._session.flush()
        await self._session.refresh(book)
        return book

    async def delete(self, book: Book) -> None:
        await self._session.delete(book)
        await self._session.flush()

    async def exists(self, title: str, author_id: int) -> bool:
        stmt = build_exists_query(title, author_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def get_by_genre(self, genre: str, exclude_id: int, limit: int) -> list[Book]:
        stmt = build_recommendations_by_genre(genre, exclude_id, limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_author(self, author_id: int, exclude_id: int, limit: int) -> list[Book]:
        stmt = build_recommendations_by_author(author_id, exclude_id, limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

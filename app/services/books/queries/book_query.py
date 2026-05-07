from typing import Optional

from sqlalchemy import Select, func, select, asc, desc
from sqlalchemy.orm import selectinload

from app.models.book import Book
from app.models.author import Author
from app.schemas.book import BookFilter


_SORT_MAP = {
    "title": Book.title,
    "published_year": Book.published_year,
    "genre": Book.genre,
    "created_at": Book.created_at,
}


def build_book_select() -> Select:
    return select(Book).options(selectinload(Book.author))


def apply_filters(stmt: Select, filters: BookFilter) -> Select:
    if filters.title:
        stmt = stmt.where(Book.title.ilike(f"%{filters.title}%"))
    if filters.author:
        stmt = stmt.join(Book.author).where(Author.name.ilike(f"%{filters.author}%"))
    if filters.genre:
        stmt = stmt.where(Book.genre == filters.genre)
    if filters.year_from:
        stmt = stmt.where(Book.published_year >= filters.year_from)
    if filters.year_to:
        stmt = stmt.where(Book.published_year <= filters.year_to)
    return stmt


def apply_sorting(stmt: Select, filters: BookFilter) -> Select:
    col = _SORT_MAP.get(filters.sort_by, Book.title)
    direction = asc if filters.sort_order == "asc" else desc
    return stmt.order_by(direction(col))


def apply_pagination(stmt: Select, filters: BookFilter) -> Select:
    offset = (filters.page - 1) * filters.page_size
    return stmt.limit(filters.page_size).offset(offset)


def build_count_query(filters: BookFilter) -> Select:
    stmt = select(func.count()).select_from(Book)
    if filters.title:
        stmt = stmt.where(Book.title.ilike(f"%{filters.title}%"))
    if filters.author:
        stmt = stmt.join(Book.author).where(Author.name.ilike(f"%{filters.author}%"))
    if filters.genre:
        stmt = stmt.where(Book.genre == filters.genre)
    if filters.year_from:
        stmt = stmt.where(Book.published_year >= filters.year_from)
    if filters.year_to:
        stmt = stmt.where(Book.published_year <= filters.year_to)
    return stmt


def build_recommendations_by_genre(genre: str, exclude_id: int, limit: int) -> Select:
    return (
        build_book_select()
        .where(Book.genre == genre, Book.id != exclude_id)
        .limit(limit)
    )


def build_recommendations_by_author(author_id: int, exclude_id: int, limit: int) -> Select:
    return (
        build_book_select()
        .where(Book.author_id == author_id, Book.id != exclude_id)
        .limit(limit)
    )


def build_exists_query(title: str, author_id: int) -> Select:
    return select(Book.id).where(Book.title == title, Book.author_id == author_id)

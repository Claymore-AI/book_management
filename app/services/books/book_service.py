import csv
import io
import json
import math

from app.models.book import Book
from app.schemas.book import (
    BookCreate, BookUpdate, BookFilter, BookListResponse,
    BookResponse, BulkImportResult, RecommendationResponse,
)
from app.services.books.interfaces.book_repository_interface import IBookRepository
from app.services.books.interfaces.book_service_interface import IBookService
from app.services.authors.interfaces.author_repository_interface import IAuthorRepository
from app.core.exceptions import BookNotFoundError, DuplicateBookError


def _to_response(book: Book) -> BookResponse:
    return BookResponse.model_validate(book)


class BookService(IBookService):

    def __init__(self, book_repo: IBookRepository, author_repo: IAuthorRepository) -> None:
        self._books = book_repo
        self._authors = author_repo

    async def create_book(self, data: BookCreate) -> BookResponse:
        author = await self._authors.get_or_create(data.author_name)
        if await self._books.exists(data.title, author.id):
            raise DuplicateBookError(data.title)
        book = await self._books.create(
            title=data.title,
            author_id=author.id,
            genre=data.genre,
            published_year=data.published_year,
            description=data.description,
            isbn=data.isbn,
        )
        return _to_response(book)

    async def get_book(self, book_id: int) -> BookResponse:
        book = await self._books.get_by_id(book_id)
        if not book:
            raise BookNotFoundError(book_id)
        return _to_response(book)

    async def list_books(self, filters: BookFilter) -> BookListResponse:
        books, total = await self._books.get_many(filters)
        total_pages = max(1, math.ceil(total / filters.page_size))
        return BookListResponse(
            items=[_to_response(b) for b in books],
            total=total,
            page=filters.page,
            page_size=filters.page_size,
            total_pages=total_pages,
        )

    async def update_book(self, book_id: int, data: BookUpdate) -> BookResponse:
        book = await self._books.get_by_id(book_id)
        if not book:
            raise BookNotFoundError(book_id)

        updates = {}
        if data.title is not None:
            updates["title"] = data.title
        if data.genre is not None:
            updates["genre"] = data.genre
        if data.published_year is not None:
            updates["published_year"] = data.published_year
        if data.description is not None:
            updates["description"] = data.description
        if data.isbn is not None:
            updates["isbn"] = data.isbn
        if data.author_name is not None:
            author = await self._authors.get_or_create(data.author_name)
            updates["author_id"] = author.id

        book = await self._books.update(book, **updates)
        return _to_response(book)

    async def delete_book(self, book_id: int) -> None:
        book = await self._books.get_by_id(book_id)
        if not book:
            raise BookNotFoundError(book_id)
        await self._books.delete(book)

    async def bulk_import(self, records: list[dict]) -> BulkImportResult:
        successful, errors = 0, []
        for idx, raw in enumerate(records):
            try:
                book_data = BookCreate(**raw)
                await self.create_book(book_data)
                successful += 1
            except Exception as exc:
                errors.append({"row": idx + 1, "data": raw, "error": str(exc)})
        return BulkImportResult(
            total_processed=len(records),
            successful=successful,
            failed=len(errors),
            errors=errors,
        )

    async def get_recommendations(self, book_id: int, limit: int = 5) -> RecommendationResponse:
        book = await self._books.get_by_id(book_id)
        if not book:
            raise BookNotFoundError(book_id)
        by_genre = await self._books.get_by_genre(book.genre, book_id, limit)
        by_author = await self._books.get_by_author(book.author_id, book_id, limit)
        return RecommendationResponse(
            by_genre=[_to_response(b) for b in by_genre],
            by_author=[_to_response(b) for b in by_author],
        )

    async def export_books(self, filters: BookFilter, fmt: str) -> bytes:
        filters.page = 1
        filters.page_size = 10_000
        books, _ = await self._books.get_many(filters)

        if fmt == "json":
            data = [_to_response(b).model_dump(mode="json") for b in books]
            return json.dumps(data, default=str, indent=2).encode()

        output = io.StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=["id", "title", "author", "genre", "published_year", "isbn", "description"],
        )
        writer.writeheader()
        for b in books:
            r = _to_response(b)
            writer.writerow({
                "id": r.id, "title": r.title, "author": r.author.name,
                "genre": r.genre, "published_year": r.published_year,
                "isbn": r.isbn or "", "description": r.description or "",
            })
        return output.getvalue().encode()

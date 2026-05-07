import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from app.services.books.book_service import BookService
from app.schemas.book import BookCreate, BookUpdate, BookFilter
from app.core.exceptions import BookNotFoundError, DuplicateBookError


def _make_author():
    a = MagicMock()
    a.id = 1
    a.name = "George Orwell"
    a.bio = None
    a.created_at = datetime(2024, 1, 1)
    return a


def _make_book(author=None):
    b = MagicMock()
    b.id = 1
    b.title = "1984"
    b.genre = "Fiction"
    b.published_year = 1949
    b.description = "Dystopian"
    b.isbn = None
    b.author_id = 1
    b.author = author or _make_author()
    b.created_at = datetime(2024, 1, 1)
    b.updated_at = datetime(2024, 1, 1)
    return b


@pytest.fixture
def book_repo():
    r = AsyncMock()
    r.exists = AsyncMock(return_value=False)
    r.create = AsyncMock(return_value=_make_book())
    r.get_by_id = AsyncMock(return_value=_make_book())
    r.get_many = AsyncMock(return_value=([_make_book()], 1))
    r.update = AsyncMock(return_value=_make_book())
    r.delete = AsyncMock(return_value=None)
    r.get_by_genre = AsyncMock(return_value=[])
    r.get_by_author = AsyncMock(return_value=[])
    return r


@pytest.fixture
def author_repo():
    r = AsyncMock()
    r.get_or_create = AsyncMock(return_value=_make_author())
    return r


@pytest.fixture
def svc(book_repo, author_repo):
    return BookService(book_repo=book_repo, author_repo=author_repo)


class TestCreateBook:
    @pytest.mark.asyncio
    async def test_success(self, svc):
        result = await svc.create_book(
            BookCreate(title="1984", author_name="George Orwell",
                       genre="Fiction", published_year=1949)
        )
        assert result.title == "1984"

    @pytest.mark.asyncio
    async def test_raises_on_duplicate(self, svc, book_repo):
        book_repo.exists.return_value = True
        with pytest.raises(DuplicateBookError):
            await svc.create_book(
                BookCreate(title="1984", author_name="George Orwell",
                           genre="Fiction", published_year=1949)
            )


class TestGetBook:
    @pytest.mark.asyncio
    async def test_returns_book(self, svc):
        result = await svc.get_book(1)
        assert result.id == 1

    @pytest.mark.asyncio
    async def test_raises_not_found(self, svc, book_repo):
        book_repo.get_by_id.return_value = None
        with pytest.raises(BookNotFoundError):
            await svc.get_book(999)


class TestListBooks:
    @pytest.mark.asyncio
    async def test_returns_paginated_list(self, svc):
        result = await svc.list_books(BookFilter())
        assert result.total == 1
        assert result.total_pages == 1
        assert len(result.items) == 1


class TestUpdateBook:
    @pytest.mark.asyncio
    async def test_success(self, svc):
        result = await svc.update_book(1, BookUpdate(title="Animal Farm"))
        assert result is not None

    @pytest.mark.asyncio
    async def test_raises_not_found(self, svc, book_repo):
        book_repo.get_by_id.return_value = None
        with pytest.raises(BookNotFoundError):
            await svc.update_book(999, BookUpdate(title="X"))


class TestDeleteBook:
    @pytest.mark.asyncio
    async def test_success(self, svc, book_repo):
        await svc.delete_book(1)
        book_repo.delete.assert_called_once()

    @pytest.mark.asyncio
    async def test_raises_not_found(self, svc, book_repo):
        book_repo.get_by_id.return_value = None
        with pytest.raises(BookNotFoundError):
            await svc.delete_book(999)


class TestBulkImport:
    @pytest.mark.asyncio
    async def test_tracks_errors_per_row(self, svc):
        records = [
            {"title": "Good", "author_name": "A", "genre": "Fiction", "published_year": 2000},
            {"title": "", "author_name": "B", "genre": "Fiction", "published_year": 2001},
        ]
        result = await svc.bulk_import(records)
        assert result.total_processed == 2
        assert result.successful == 1
        assert result.failed == 1


class TestRecommendations:
    @pytest.mark.asyncio
    async def test_returns_both_lists(self, svc):
        result = await svc.get_recommendations(1)
        assert hasattr(result, "by_genre")
        assert hasattr(result, "by_author")

    @pytest.mark.asyncio
    async def test_raises_not_found(self, svc, book_repo):
        book_repo.get_by_id.return_value = None
        with pytest.raises(BookNotFoundError):
            await svc.get_recommendations(999)

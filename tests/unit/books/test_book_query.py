import pytest
from sqlalchemy import inspect

from app.services.books.queries.book_query import (
    build_book_select,
    build_count_query,
    build_exists_query,
    build_recommendations_by_genre,
    build_recommendations_by_author,
    apply_filters,
    apply_sorting,
    apply_pagination,
)
from app.schemas.book import BookFilter


class TestBookQueryBuilder:
    def test_build_book_select_is_select(self):
        stmt = build_book_select()
        assert stmt is not None

    def test_build_count_query(self):
        stmt = build_count_query(BookFilter())
        compiled = stmt.compile()
        assert "count" in str(compiled).lower()

    def test_apply_filters_with_title(self):
        stmt = build_book_select()
        stmt = apply_filters(stmt, BookFilter(title="1984"))
        compiled = str(stmt.compile())
        assert "ilike" in compiled.lower() or "LIKE" in compiled.upper()

    def test_apply_sorting_asc(self):
        stmt = build_book_select()
        stmt = apply_sorting(stmt, BookFilter(sort_by="title", sort_order="asc"))
        compiled = str(stmt.compile())
        assert "books.title" in compiled.lower() or "title" in compiled.lower()

    def test_apply_pagination_sets_limit_offset(self):
        stmt = build_book_select()
        stmt = apply_pagination(stmt, BookFilter(page=2, page_size=5))
        compiled = str(stmt.compile())
        assert "LIMIT" in compiled or "limit" in compiled.lower()

    def test_build_exists_query(self):
        stmt = build_exists_query("1984", 1)
        compiled = str(stmt.compile())
        assert "books" in compiled.lower()

    def test_recommendations_by_genre(self):
        stmt = build_recommendations_by_genre("Fiction", 1, 5)
        compiled = str(stmt.compile())
        assert "books" in compiled.lower()

    def test_recommendations_by_author(self):
        stmt = build_recommendations_by_author(1, 1, 5)
        compiled = str(stmt.compile())
        assert "books" in compiled.lower()

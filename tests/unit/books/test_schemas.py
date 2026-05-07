import pytest
from pydantic import ValidationError
from app.schemas.book import BookCreate, BookUpdate, BookFilter


class TestBookCreate:
    def test_valid(self):
        b = BookCreate(title="Clean Code", author_name="Robert Martin",
                       genre="Technology", published_year=2008)
        assert b.title == "Clean Code"

    def test_blank_title_raises(self):
        with pytest.raises(ValidationError):
            BookCreate(title="  ", author_name="A", genre="Fiction", published_year=2000)

    def test_blank_author_raises(self):
        with pytest.raises(ValidationError):
            BookCreate(title="T", author_name="", genre="Fiction", published_year=2000)

    def test_invalid_genre_raises(self):
        with pytest.raises(ValidationError):
            BookCreate(title="T", author_name="A", genre="Cooking", published_year=2000)

    def test_year_too_old_raises(self):
        with pytest.raises(ValidationError):
            BookCreate(title="T", author_name="A", genre="Fiction", published_year=1799)

    def test_future_year_raises(self):
        with pytest.raises(ValidationError):
            BookCreate(title="T", author_name="A", genre="Fiction", published_year=3000)


class TestBookFilter:
    def test_defaults(self):
        f = BookFilter()
        assert f.page == 1
        assert f.page_size == 10
        assert f.sort_by == "title"
        assert f.sort_order == "asc"

    def test_invalid_sort_by_raises(self):
        with pytest.raises(ValidationError):
            BookFilter(sort_by="injected")

    def test_invalid_sort_order_raises(self):
        with pytest.raises(ValidationError):
            BookFilter(sort_order="sideways")

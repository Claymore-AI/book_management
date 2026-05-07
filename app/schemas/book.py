from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator

from app.schemas.author import AuthorResponse

CURRENT_YEAR = date.today().year

VALID_GENRES = {
    "Fiction", "Non-Fiction", "Science", "History", "Biography",
    "Fantasy", "Mystery", "Thriller", "Romance", "Horror",
    "Self-Help", "Technology", "Philosophy", "Poetry", "Children",
}

VALID_SORT_FIELDS = {"title", "published_year", "genre", "created_at"}


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    author_name: str = Field(..., min_length=1, max_length=300)
    genre: str
    published_year: int
    description: Optional[str] = Field(None, max_length=2000)
    isbn: Optional[str] = Field(None, max_length=20)

    @field_validator("title", "author_name")
    @classmethod
    def must_not_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Must not be blank")
        return v.strip()

    @field_validator("genre")
    @classmethod
    def genre_must_be_valid(cls, v: str) -> str:
        if v not in VALID_GENRES:
            raise ValueError(f"genre must be one of {sorted(VALID_GENRES)}")
        return v

    @field_validator("published_year")
    @classmethod
    def year_must_be_valid(cls, v: int) -> int:
        if v < 1800 or v > CURRENT_YEAR:
            raise ValueError(f"published_year must be between 1800 and {CURRENT_YEAR}")
        return v


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    author_name: Optional[str] = Field(None, min_length=1, max_length=300)
    genre: Optional[str] = None
    published_year: Optional[int] = None
    description: Optional[str] = Field(None, max_length=2000)
    isbn: Optional[str] = Field(None, max_length=20)

    @field_validator("genre")
    @classmethod
    def genre_must_be_valid(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in VALID_GENRES:
            raise ValueError(f"genre must be one of {sorted(VALID_GENRES)}")
        return v

    @field_validator("published_year")
    @classmethod
    def year_must_be_valid(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 1800 or v > CURRENT_YEAR):
            raise ValueError(f"published_year must be between 1800 and {CURRENT_YEAR}")
        return v


class BookResponse(BaseModel):
    id: int
    title: str
    genre: str
    published_year: int
    description: Optional[str]
    isbn: Optional[str]
    author: AuthorResponse
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BookListResponse(BaseModel):
    items: list[BookResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class BookFilter(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    genre: Optional[str] = None
    year_from: Optional[int] = None
    year_to: Optional[int] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)
    sort_by: str = Field(default="title")
    sort_order: str = Field(default="asc")

    @field_validator("sort_by")
    @classmethod
    def validate_sort_by(cls, v: str) -> str:
        if v not in VALID_SORT_FIELDS:
            raise ValueError(f"sort_by must be one of {VALID_SORT_FIELDS}")
        return v

    @field_validator("sort_order")
    @classmethod
    def validate_sort_order(cls, v: str) -> str:
        if v.lower() not in {"asc", "desc"}:
            raise ValueError("sort_order must be 'asc' or 'desc'")
        return v.lower()


class BulkImportResult(BaseModel):
    total_processed: int
    successful: int
    failed: int
    errors: list[dict]


class RecommendationResponse(BaseModel):
    by_genre: list[BookResponse]
    by_author: list[BookResponse]

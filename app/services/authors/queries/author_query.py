from sqlalchemy import Select, select

from app.models.author import Author


def build_author_by_name(name: str) -> Select:
    return select(Author).where(Author.name == name)


def build_author_by_id(author_id: int) -> Select:
    return select(Author).where(Author.id == author_id)


def build_all_authors() -> Select:
    return select(Author).order_by(Author.name)

from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.author import Author
from app.services.authors.interfaces.author_repository_interface import IAuthorRepository
from app.services.authors.queries.author_query import (
    build_author_by_name,
    build_author_by_id,
    build_all_authors,
)


class AuthorRepository(IAuthorRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_or_create(self, name: str, bio: Optional[str] = None) -> Author:
        stmt = build_author_by_name(name.strip())
        result = await self._session.execute(stmt)
        author = result.scalar_one_or_none()
        if author is None:
            author = Author(name=name.strip(), bio=bio)
            self._session.add(author)
            await self._session.flush()
            await self._session.refresh(author)
        return author

    async def get_by_id(self, author_id: int) -> Optional[Author]:
        stmt = build_author_by_id(author_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Optional[Author]:
        stmt = build_author_by_name(name)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Author]:
        result = await self._session.execute(build_all_authors())
        return list(result.scalars().all())

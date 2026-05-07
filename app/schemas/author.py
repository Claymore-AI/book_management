from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class AuthorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=300)
    bio: Optional[str] = Field(None, max_length=2000)


class AuthorCreate(AuthorBase):
    pass


class AuthorResponse(BaseModel):
    id: int
    name: str
    bio: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}

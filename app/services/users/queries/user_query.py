from sqlalchemy import Select, select, or_

from app.models.user import User


def build_user_by_username(username: str) -> Select:
    return select(User).where(User.username == username)


def build_user_by_id(user_id: int) -> Select:
    return select(User).where(User.id == user_id)


def build_user_exists(username: str, email: str) -> Select:
    return select(User.id).where(or_(User.username == username, User.email == email))

from app.core.exceptions import DuplicateUserError, InvalidCredentialsError
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, TokenResponse
from app.services.users.interfaces.user_repository_interface import IUserRepository


class UserService:

    def __init__(self, user_repo: IUserRepository) -> None:
        self._users = user_repo

    async def register(self, data: UserCreate) -> UserResponse:
        if await self._users.exists(data.username, data.email):
            raise DuplicateUserError(data.username)
        user = await self._users.create(
            username=data.username,
            email=data.email,
            hashed_password=hash_password(data.password),
        )
        return UserResponse.model_validate(user)

    async def login(self, username: str, password: str) -> TokenResponse:
        user = await self._users.get_by_username(username)
        if not user or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError()
        token = create_access_token({"sub": str(user.id), "username": user.username})
        return TokenResponse(access_token=token)

    async def get_by_id(self, user_id: int) -> User | None:
        return await self._users.get_by_id(user_id)

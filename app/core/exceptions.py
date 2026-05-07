from fastapi import HTTPException, status


class BookNotFoundError(HTTPException):
    def __init__(self, book_id: int):
        super().__init__(status.HTTP_404_NOT_FOUND, f"Book {book_id} not found")


class AuthorNotFoundError(HTTPException):
    def __init__(self, author_id: int):
        super().__init__(status.HTTP_404_NOT_FOUND, f"Author {author_id} not found")


class DuplicateBookError(HTTPException):
    def __init__(self, title: str):
        super().__init__(status.HTTP_409_CONFLICT, f"Book '{title}' by this author already exists")


class InvalidCredentialsError(HTTPException):
    def __init__(self):
        super().__init__(
            status.HTTP_401_UNAUTHORIZED,
            "Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )


class DuplicateUserError(HTTPException):
    def __init__(self, username: str):
        super().__init__(status.HTTP_409_CONFLICT, f"User '{username}' already exists")


class InvalidTokenError(HTTPException):
    def __init__(self):
        super().__init__(
            status.HTTP_401_UNAUTHORIZED,
            "Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.exceptions import InvalidTokenError
from app.core.security import decode_access_token
from app.orchestration.book_orchestration_service import orchestration_service, BookOrchestrationService

http_bearer = HTTPBearer()


async def get_orchestration_service() -> BookOrchestrationService:
    return orchestration_service


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(http_bearer),
    svc: BookOrchestrationService = Depends(get_orchestration_service),
) -> dict:
    payload = decode_access_token(credentials.credentials)
    if not payload or "sub" not in payload:
        raise InvalidTokenError()
    user = await svc.get_user_by_id(int(payload["sub"]))
    if not user or not user.is_active:
        raise InvalidTokenError()
    return user

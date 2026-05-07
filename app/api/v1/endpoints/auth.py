from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_current_user, get_orchestration_service
from app.orchestration.book_orchestration_service import BookOrchestrationService
from app.schemas.user import UserCreate, UserResponse, TokenResponse, LoginRequest

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    data: UserCreate,
    svc: BookOrchestrationService = Depends(get_orchestration_service),
):
    return await svc.register_user(data)


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    svc: BookOrchestrationService = Depends(get_orchestration_service),
):
    return await svc.login_user(data.username, data.password)


@router.get("/me", response_model=UserResponse)
async def me(current_user=Depends(get_current_user)):
    return current_user

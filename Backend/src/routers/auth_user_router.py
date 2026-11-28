from fastapi import APIRouter, Depends

from Backend.src.dto.user_dto.auth_user_schema import LoginRequest, LoginResponse
from Backend.src.dto.user_dto.user_schema import UserDetailResponse
from Backend.src.models.UserModel import UserModel
from Backend.src.routers.dependencies import get_auth_user_service, get_current_user
from Backend.src.services.interfaces.auth_user_service import AuthUserService

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    service: AuthUserService = Depends(get_auth_user_service),
) -> LoginResponse:
    return service.authenticate_user(payload)


@router.get("/me", response_model=UserDetailResponse)
def me(current_user: UserModel = Depends(get_current_user)) -> UserDetailResponse:
    return UserDetailResponse.model_validate(current_user)


@router.post("/logout")
def logout(current_user: UserModel = Depends(get_current_user)) -> dict[str, str]:
    return {"message": "Logged out successfully"}

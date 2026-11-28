from fastapi import APIRouter, Depends, Query, status

from Backend.src.routers.dependencies import get_user_service, get_current_user
from Backend.src.dto.user_dto.user_schema import (
    UserCreate,
    UserDetailResponse,
    UserResponse,
    UserUpdate,
)
from Backend.src.services.interfaces.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"],dependencies=[Depends(get_current_user)],)


@router.get("/", response_model=list[UserResponse])
def list_users(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    role_id: int | None = Query(default=None, gt=0),
    service: UserService = Depends(get_user_service),
) -> list[UserResponse]:
    if role_id is not None:
        return service.get_by_role_id(role_id=role_id, skip=skip, limit=limit)
    return service.get_all(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserDetailResponse)
def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
) -> UserDetailResponse:
    return service.get_by_id(user_id)


@router.post(
    "/", response_model=UserDetailResponse, status_code=status.HTTP_201_CREATED
)
def create_user(
    payload: UserCreate,
    service: UserService = Depends(get_user_service),
) -> UserDetailResponse:
    return service.create(payload)


@router.put("/{user_id}", response_model=UserDetailResponse)
def update_user(
    user_id: int,
    payload: UserUpdate,
    service: UserService = Depends(get_user_service),
) -> UserDetailResponse:
    return service.update(user_id, payload)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
) -> None:
    service.delete(user_id)

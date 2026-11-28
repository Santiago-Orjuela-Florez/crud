from fastapi import APIRouter, Depends, Query, status

from Backend.src.dto.user_dto.user_schema import (
    UserCreate,
    UserDetailResponse,
    UserResponse,
    UserUpdate,
)
from Backend.src.models.UserModel import UserModel
from Backend.src.routers.dependencies import (
    get_current_user,
    get_role_service,
    get_user_role_name,
    get_user_service,
    require_roles,
)
from Backend.src.services.exceptions import BusinessRuleException, ForbiddenException
from Backend.src.services.interfaces.role_service import RoleService
from Backend.src.services.interfaces.user_service import UserService

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[Depends(get_current_user)],
)


@router.get(
    "/",
    response_model=list[UserResponse],
    dependencies=[Depends(require_roles("ADMIN", "COORDINADOR"))],
)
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
    current_user: UserModel = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
) -> UserDetailResponse:
    role_name = get_user_role_name(current_user)
    if role_name not in {"ADMIN", "COORDINADOR"} and current_user.id != user_id:
        raise ForbiddenException("You can only view your own user profile")
    return service.get_by_id(user_id)


@router.post(
    "/",
    response_model=UserDetailResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    payload: UserCreate,
    current_user: UserModel = Depends(require_roles("ADMIN", "COORDINADOR")),
    service: UserService = Depends(get_user_service),
    role_service: RoleService = Depends(get_role_service),
) -> UserDetailResponse:
    if get_user_role_name(current_user) == "COORDINADOR":
        target_role = role_service.get_by_id(payload.role_id)
        if target_role.name.upper() == "ADMIN":
            raise ForbiddenException("Coordinators cannot create ADMIN users")
    return service.create(payload)


@router.put("/{user_id}", response_model=UserDetailResponse)
def update_user(
    user_id: int,
    payload: UserUpdate,
    current_user: UserModel = Depends(require_roles("ADMIN", "COORDINADOR")),
    service: UserService = Depends(get_user_service),
    role_service: RoleService = Depends(get_role_service),
) -> UserDetailResponse:
    if get_user_role_name(current_user) == "COORDINADOR":
        existing = service.get_by_id(user_id)
        if existing.role and existing.role.name.upper() == "ADMIN":
            raise ForbiddenException("Coordinators cannot modify ADMIN users")
        if payload.role_id is not None:
            target_role = role_service.get_by_id(payload.role_id)
            if target_role.name.upper() == "ADMIN":
                raise ForbiddenException("Coordinators cannot assign the ADMIN role")
    return service.update(user_id, payload)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_user(
    user_id: int,
    current_user: UserModel = Depends(require_roles("ADMIN")),
    service: UserService = Depends(get_user_service),
) -> None:
    if user_id == current_user.id:
        raise BusinessRuleException("You cannot delete your own user account")
    service.delete(user_id)

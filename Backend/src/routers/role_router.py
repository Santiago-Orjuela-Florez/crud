from fastapi import APIRouter, Depends, Query, status

from Backend.src.dto.user_dto.role_schema import RoleCreate, RoleResponse, RoleUpdate
from Backend.src.routers.dependencies import (
    get_current_user,
    get_role_service,
    require_roles,
)
from Backend.src.services.interfaces.role_service import RoleService

router = APIRouter(
    prefix="/roles",
    tags=["Roles"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/", response_model=list[RoleResponse])
def list_roles(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: RoleService = Depends(get_role_service),
) -> list[RoleResponse]:
    return service.get_all(skip=skip, limit=limit)


@router.get("/{role_id}", response_model=RoleResponse)
def get_role(
    role_id: int,
    service: RoleService = Depends(get_role_service),
) -> RoleResponse:
    return service.get_by_id(role_id)


@router.post(
    "/",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN"))],
)
def create_role(
    payload: RoleCreate,
    service: RoleService = Depends(get_role_service),
) -> RoleResponse:
    return service.create(payload)


@router.put(
    "/{role_id}",
    response_model=RoleResponse,
    dependencies=[Depends(require_roles("ADMIN"))],
)
def update_role(
    role_id: int,
    payload: RoleUpdate,
    service: RoleService = Depends(get_role_service),
) -> RoleResponse:
    return service.update(role_id, payload)


@router.delete(
    "/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("ADMIN"))],
)
def delete_role(
    role_id: int,
    service: RoleService = Depends(get_role_service),
) -> None:
    service.delete(role_id)

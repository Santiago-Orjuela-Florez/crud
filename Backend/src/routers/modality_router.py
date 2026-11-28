from fastapi import APIRouter, Depends, Query, status

from Backend.src.dto.course_dto.modality_schema import (
    ModalityCreate,
    ModalityResponse,
    ModalityUpdate,
)
from Backend.src.routers.dependencies import (
    get_current_user,
    get_modality_service,
    require_roles,
)
from Backend.src.services.interfaces.modality_service import ModalityService

router = APIRouter(
    prefix="/modalities",
    tags=["Modalities"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/", response_model=list[ModalityResponse])
def list_modalities(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: ModalityService = Depends(get_modality_service),
) -> list[ModalityResponse]:
    return service.get_all(skip=skip, limit=limit)


@router.get("/{modality_id}", response_model=ModalityResponse)
def get_modality(
    modality_id: int,
    service: ModalityService = Depends(get_modality_service),
) -> ModalityResponse:
    return service.get_by_id(modality_id)


@router.post(
    "/",
    response_model=ModalityResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN", "COORDINADOR"))],
)
def create_modality(
    payload: ModalityCreate,
    service: ModalityService = Depends(get_modality_service),
) -> ModalityResponse:
    return service.create(payload)


@router.put(
    "/{modality_id}",
    response_model=ModalityResponse,
    dependencies=[Depends(require_roles("ADMIN", "COORDINADOR"))],
)
def update_modality(
    modality_id: int,
    payload: ModalityUpdate,
    service: ModalityService = Depends(get_modality_service),
) -> ModalityResponse:
    return service.update(modality_id, payload)


@router.delete(
    "/{modality_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("ADMIN", "COORDINADOR"))],
)
def delete_modality(
    modality_id: int,
    service: ModalityService = Depends(get_modality_service),
) -> None:
    service.delete(modality_id)

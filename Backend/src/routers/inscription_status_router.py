from fastapi import APIRouter, Depends, Query, status

from Backend.src.routers.dependencies import get_inscription_status_service, get_current_user
from Backend.src.dto.course_dto.inscription_status_schema import (
    InscriptionStatusCreate,
    InscriptionStatusResponse,
    InscriptionStatusUpdate,
)
from Backend.src.services.interfaces.inscription_status_service import InscriptionStatusService

router = APIRouter(prefix="/inscription-statuses", tags=["Inscription Statuses"],dependencies=[Depends(get_current_user)],)


@router.get("/", response_model=list[InscriptionStatusResponse])
def list_inscription_statuses(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: InscriptionStatusService = Depends(get_inscription_status_service),
) -> list[InscriptionStatusResponse]:
    return service.get_all(skip=skip, limit=limit)


@router.get("/{status_id}", response_model=InscriptionStatusResponse)
def get_inscription_status(
    status_id: int,
    service: InscriptionStatusService = Depends(get_inscription_status_service),
) -> InscriptionStatusResponse:
    return service.get_by_id(status_id)


@router.post(
    "/", response_model=InscriptionStatusResponse, status_code=status.HTTP_201_CREATED
)
def create_inscription_status(
    payload: InscriptionStatusCreate,
    service: InscriptionStatusService = Depends(get_inscription_status_service),
) -> InscriptionStatusResponse:
    return service.create(payload)


@router.put("/{status_id}", response_model=InscriptionStatusResponse)
def update_inscription_status(
    status_id: int,
    payload: InscriptionStatusUpdate,
    service: InscriptionStatusService = Depends(get_inscription_status_service),
) -> InscriptionStatusResponse:
    return service.update(status_id, payload)


@router.delete("/{status_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_inscription_status(
    status_id: int,
    service: InscriptionStatusService = Depends(get_inscription_status_service),
) -> None:
    service.delete(status_id)

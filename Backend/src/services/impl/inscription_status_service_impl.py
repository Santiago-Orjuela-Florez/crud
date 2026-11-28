from Backend.src.models.InscriptionStatusModel import InscriptionStatusModel
from Backend.src.repositories.inscription_status_repository import InscriptionStatusRepository
from Backend.src.dto.course_dto.inscription_status_schema import (
    InscriptionStatusCreate,
    InscriptionStatusResponse,
    InscriptionStatusUpdate,
)
from Backend.src.services.exceptions import ConflictException, NotFoundException
from Backend.src.services.interfaces.inscription_status_service import InscriptionStatusService


class InscriptionStatusServiceImpl(InscriptionStatusService):
    def __init__(self, status_repository: InscriptionStatusRepository) -> None:
        self.status_repository = status_repository

    def get_by_id(self, status_id: int) -> InscriptionStatusResponse:
        status = self.status_repository.get_by_id(status_id)
        if not status:
            raise NotFoundException(
                f"InscriptionStatus with id {status_id} not found"
            )
        return InscriptionStatusResponse.model_validate(status)

    def get_all(
        self, skip: int = 0, limit: int = 100
    ) -> list[InscriptionStatusResponse]:
        statuses = self.status_repository.get_all(skip=skip, limit=limit)
        return [InscriptionStatusResponse.model_validate(s) for s in statuses]

    def create(self, data: InscriptionStatusCreate) -> InscriptionStatusResponse:
        if self.status_repository.get_by_name(data.name):
            raise ConflictException(
                f"InscriptionStatus '{data.name}' already exists"
            )
        status = self.status_repository.create(
            InscriptionStatusModel(**data.model_dump())
        )
        return InscriptionStatusResponse.model_validate(status)

    def update(
        self, status_id: int, data: InscriptionStatusUpdate
    ) -> InscriptionStatusResponse:
        status = self.status_repository.get_by_id(status_id)
        if not status:
            raise NotFoundException(
                f"InscriptionStatus with id {status_id} not found"
            )

        update_data = data.model_dump(exclude_unset=True)
        if "name" in update_data and update_data["name"] != status.name:
            if self.status_repository.get_by_name(update_data["name"]):
                raise ConflictException(
                    f"InscriptionStatus '{update_data['name']}' already exists"
                )

        updated = self.status_repository.update(status, update_data)
        return InscriptionStatusResponse.model_validate(updated)

    def delete(self, status_id: int) -> None:
        status = self.status_repository.get_by_id(status_id)
        if not status:
            raise NotFoundException(
                f"InscriptionStatus with id {status_id} not found"
            )
        self.status_repository.delete(status)

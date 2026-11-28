from Backend.src.models.ModalityModel import ModalityModel
from Backend.src.repositories.modality_repository import ModalityRepository
from Backend.src.dto.course_dto.modality_schema import (
    ModalityCreate,
    ModalityResponse,
    ModalityUpdate,
)
from Backend.src.services.exceptions import ConflictException, NotFoundException
from Backend.src.services.interfaces.modality_service import ModalityService


class ModalityServiceImpl(ModalityService):
    def __init__(self, modality_repository: ModalityRepository) -> None:
        self.modality_repository = modality_repository

    def get_by_id(self, modality_id: int) -> ModalityResponse:
        modality = self.modality_repository.get_by_id(modality_id)
        if not modality:
            raise NotFoundException(f"Modality with id {modality_id} not found")
        return ModalityResponse.model_validate(modality)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[ModalityResponse]:
        modalities = self.modality_repository.get_all(skip=skip, limit=limit)
        return [ModalityResponse.model_validate(m) for m in modalities]

    def create(self, data: ModalityCreate) -> ModalityResponse:
        if self.modality_repository.get_by_name(data.name):
            raise ConflictException(f"Modality '{data.name}' already exists")
        modality = self.modality_repository.create(ModalityModel(**data.model_dump()))
        return ModalityResponse.model_validate(modality)

    def update(self, modality_id: int, data: ModalityUpdate) -> ModalityResponse:
        modality = self.modality_repository.get_by_id(modality_id)
        if not modality:
            raise NotFoundException(f"Modality with id {modality_id} not found")

        update_data = data.model_dump(exclude_unset=True)
        if "name" in update_data and update_data["name"] != modality.name:
            if self.modality_repository.get_by_name(update_data["name"]):
                raise ConflictException(
                    f"Modality '{update_data['name']}' already exists"
                )

        updated = self.modality_repository.update(modality, update_data)
        return ModalityResponse.model_validate(updated)

    def delete(self, modality_id: int) -> None:
        modality = self.modality_repository.get_by_id(modality_id)
        if not modality:
            raise NotFoundException(f"Modality with id {modality_id} not found")
        self.modality_repository.delete(modality)

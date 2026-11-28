from abc import ABC, abstractmethod

from Backend.src.dto.course_dto.modality_schema import (
    ModalityCreate,
    ModalityResponse,
    ModalityUpdate,
)


class ModalityService(ABC):
    @abstractmethod
    def get_by_id(self, modality_id: int) -> ModalityResponse:
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> list[ModalityResponse]:
        pass

    @abstractmethod
    def create(self, data: ModalityCreate) -> ModalityResponse:
        pass

    @abstractmethod
    def update(self, modality_id: int, data: ModalityUpdate) -> ModalityResponse:
        pass

    @abstractmethod
    def delete(self, modality_id: int) -> None:
        pass

from abc import ABC, abstractmethod

from Backend.src.dto.course_dto.inscription_status_schema import (
    InscriptionStatusCreate,
    InscriptionStatusResponse,
    InscriptionStatusUpdate,
)


class InscriptionStatusService(ABC):
    @abstractmethod
    def get_by_id(self, status_id: int) -> InscriptionStatusResponse:
        pass

    @abstractmethod
    def get_all(
        self, skip: int = 0, limit: int = 100
    ) -> list[InscriptionStatusResponse]:
        pass

    @abstractmethod
    def create(self, data: InscriptionStatusCreate) -> InscriptionStatusResponse:
        pass

    @abstractmethod
    def update(
        self, status_id: int, data: InscriptionStatusUpdate
    ) -> InscriptionStatusResponse:
        pass

    @abstractmethod
    def delete(self, status_id: int) -> None:
        pass

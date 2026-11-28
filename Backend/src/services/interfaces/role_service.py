from abc import ABC, abstractmethod

from Backend.src.dto.user_dto.role_schema import RoleCreate, RoleResponse, RoleUpdate


class RoleService(ABC):
    @abstractmethod
    def get_by_id(self, role_id: int) -> RoleResponse:
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> list[RoleResponse]:
        pass

    @abstractmethod
    def create(self, data: RoleCreate) -> RoleResponse:
        pass

    @abstractmethod
    def update(self, role_id: int, data: RoleUpdate) -> RoleResponse:
        pass

    @abstractmethod
    def delete(self, role_id: int) -> None:
        pass

from abc import ABC, abstractmethod

from Backend.src.dto.user_dto.user_schema import (
    UserCreate,
    UserDetailResponse,
    UserResponse,
    UserUpdate,
)


class UserService(ABC):
    @abstractmethod
    def get_by_id(self, user_id: int) -> UserDetailResponse:
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> UserDetailResponse:
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> list[UserResponse]:
        pass

    @abstractmethod
    def get_by_role_id(
        self, role_id: int, skip: int = 0, limit: int = 100
    ) -> list[UserResponse]:
        pass

    @abstractmethod
    def create(self, data: UserCreate) -> UserDetailResponse:
        pass

    @abstractmethod
    def update(self, user_id: int, data: UserUpdate) -> UserDetailResponse:
        pass

    @abstractmethod
    def delete(self, user_id: int) -> None:
        pass

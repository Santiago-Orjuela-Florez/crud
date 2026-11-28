from abc import ABC, abstractmethod

from Backend.src.dto.user_dto.auth_user_schema import (LoginRequest, LoginResponse)


class AuthUserService(ABC):
    @abstractmethod
    def authenticate_user(self, request: LoginRequest) -> LoginResponse:
        pass

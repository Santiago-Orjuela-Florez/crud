from Backend.src.services.exceptions import UnauthorizedException
from Backend.src.services.interfaces.auth_user_service import AuthUserService
from Backend.src.config.security import verify_password, create_token
from Backend.src.repositories.user_repository import UserRepository
from Backend.src.dto.user_dto.auth_user_schema import (LoginRequest, LoginResponse)


class AuthUserServiceImpl(AuthUserService):
    def __init__(self, user_repository: UserRepository) -> None:
        self.userRepository = user_repository

    def authenticate_user(self, request: LoginRequest) -> LoginResponse:
        user = self.userRepository.get_by_email(request.email)
        if not user or not verify_password(request.password, user.password_hash):
            raise UnauthorizedException("Incorrect email or password")

        token = create_token({"sub": str(user.id), "role_id": user.role_id})
        return LoginResponse(access_token=token)
from Backend.src.models.UserModel import UserModel
from Backend.src.repositories.role_repository import RoleRepository
from Backend.src.repositories.user_repository import UserRepository
from Backend.src.dto.user_dto.user_schema import (
    UserCreate,
    UserDetailResponse,
    UserResponse,
    UserUpdate,
)
from Backend.src.services.exceptions import ConflictException, NotFoundException
from Backend.src.services.interfaces.user_service import UserService
from Backend.src.config.security import  password_hash


class UserServiceImpl(UserService):
    def __init__(
        self,
        user_repository: UserRepository,
        role_repository: RoleRepository,
    ) -> None:
        self.user_repository = user_repository
        self.role_repository = role_repository

    def get_by_id(self, user_id: int) -> UserDetailResponse:
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise NotFoundException(f"User with id {user_id} not found")
        return UserDetailResponse.model_validate(user)

    def get_by_email(self, email: str) -> UserDetailResponse:
        user = self.user_repository.get_by_email(email)
        if not user:
            raise NotFoundException(f"User with email '{email}' not found")
        return UserDetailResponse.model_validate(user)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[UserResponse]:
        users = self.user_repository.get_all(skip=skip, limit=limit)
        return [UserResponse.model_validate(user) for user in users]

    def get_by_role_id(
        self, role_id: int, skip: int = 0, limit: int = 100
    ) -> list[UserResponse]:
        if not self.role_repository.get_by_id(role_id):
            raise NotFoundException(f"Role with id {role_id} not found")
        users = self.user_repository.get_by_role_id(
            role_id=role_id, skip=skip, limit=limit
        )
        return [UserResponse.model_validate(user) for user in users]

    def create(self, data: UserCreate) -> UserDetailResponse:
        if self.user_repository.get_by_email(data.email):
            raise ConflictException(f"Email '{data.email}' is already registered")
        if not self.role_repository.get_by_id(data.role_id):
            raise NotFoundException(f"Role with id {data.role_id} not found")


        user_data = data.model_dump(exclude={"password"})
        user_model = UserModel(
            **user_data,
            password_hash=password_hash(data.password),
        )
        user = self.user_repository.create(user_model)
        return UserDetailResponse.model_validate(user)

    def update(self, user_id: int, data: UserUpdate) -> UserDetailResponse:
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise NotFoundException(f"User with id {user_id} not found")

        update_data = data.model_dump(exclude_unset=True)
        if "email" in update_data and update_data["email"] != user.email:
            if self.user_repository.get_by_email(update_data["email"]):
                raise ConflictException(
                    f"Email '{update_data['email']}' is already registered"
                )
        if "role_id" in update_data and update_data["role_id"] is not None:
            if not self.role_repository.get_by_id(update_data["role_id"]):
                raise NotFoundException(
                    f"Role with id {update_data['role_id']} not found"
                )

        updated = self.user_repository.update(user, update_data)
        return UserDetailResponse.model_validate(updated)

    def delete(self, user_id: int) -> None:
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise NotFoundException(f"User with id {user_id} not found")
        self.user_repository.delete(user)

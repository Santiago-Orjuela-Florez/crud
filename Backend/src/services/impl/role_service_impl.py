from Backend.src.models.RoleModel import RoleModel
from Backend.src.repositories.role_repository import RoleRepository
from Backend.src.dto.user_dto.role_schema import RoleCreate, RoleResponse, RoleUpdate
from Backend.src.services.exceptions import ConflictException, NotFoundException
from Backend.src.services.interfaces.role_service import RoleService


class RoleServiceImpl(RoleService):
    def __init__(self, role_repository: RoleRepository) -> None:
        self.role_repository = role_repository

    def get_by_id(self, role_id: int) -> RoleResponse:
        role = self.role_repository.get_by_id(role_id)
        if not role:
            raise NotFoundException(f"Role with id {role_id} not found")
        return RoleResponse.model_validate(role)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[RoleResponse]:
        roles = self.role_repository.get_all(skip=skip, limit=limit)
        return [RoleResponse.model_validate(role) for role in roles]

    def create(self, data: RoleCreate) -> RoleResponse:
        if self.role_repository.get_by_name(data.name):
            raise ConflictException(f"Role '{data.name}' already exists")
        role = self.role_repository.create(RoleModel(**data.model_dump()))
        return RoleResponse.model_validate(role)

    def update(self, role_id: int, data: RoleUpdate) -> RoleResponse:
        role = self.role_repository.get_by_id(role_id)
        if not role:
            raise NotFoundException(f"Role with id {role_id} not found")

        update_data = data.model_dump(exclude_unset=True)
        if "name" in update_data and update_data["name"] != role.name:
            if self.role_repository.get_by_name(update_data["name"]):
                raise ConflictException(
                    f"Role '{update_data['name']}' already exists"
                )

        updated = self.role_repository.update(role, update_data)
        return RoleResponse.model_validate(updated)

    def delete(self, role_id: int) -> None:
        role = self.role_repository.get_by_id(role_id)
        if not role:
            raise NotFoundException(f"Role with id {role_id} not found")
        self.role_repository.delete(role)

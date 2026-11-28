from sqlalchemy import select
from sqlalchemy.orm import Session

from Backend.src.models.RoleModel import RoleModel
from Backend.src.repositories.base_repository import BaseRepository


class RoleRepository(BaseRepository[RoleModel]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, RoleModel)

    def get_by_name(self, name: str) -> RoleModel | None:
        stmt = select(RoleModel).where(RoleModel.name == name)
        return self.session.scalar(stmt)
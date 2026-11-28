from sqlalchemy import select
from sqlalchemy.orm import Session

from Backend.src.models.UserModel import UserModel
from Backend.src.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[UserModel]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, UserModel)

    def get_by_email(self, email: str) -> UserModel | None:
        stmt = select(UserModel).where(UserModel.email == email)
        return self.session.scalar(stmt)

    def get_by_role_id(
        self, role_id: int, skip: int = 0, limit: int = 100
    ) -> list[UserModel]:
        stmt = (
            select(UserModel)
            .where(UserModel.role_id == role_id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())
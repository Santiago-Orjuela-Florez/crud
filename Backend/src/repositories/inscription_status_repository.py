from sqlalchemy import select
from sqlalchemy.orm import Session

from Backend.src.models.InscriptionStatusModel import InscriptionStatusModel
from Backend.src.repositories.base_repository import BaseRepository


class InscriptionStatusRepository(BaseRepository[InscriptionStatusModel]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, InscriptionStatusModel)

    def get_by_name(self, name: str) -> InscriptionStatusModel | None:
        stmt = select(InscriptionStatusModel).where(
            InscriptionStatusModel.name == name
        )
        return self.session.scalar(stmt)

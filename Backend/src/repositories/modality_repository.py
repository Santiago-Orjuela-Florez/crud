from sqlalchemy import select
from sqlalchemy.orm import Session

from Backend.src.models.ModalityModel import ModalityModel
from Backend.src.repositories.base_repository import BaseRepository


class ModalityRepository(BaseRepository[ModalityModel]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, ModalityModel)

    def get_by_name(self, name: str) -> ModalityModel | None:
        stmt = select(ModalityModel).where(ModalityModel.name == name)
        return self.session.scalar(stmt)

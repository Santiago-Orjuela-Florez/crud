from sqlalchemy import select
from sqlalchemy.orm import Session

from Backend.src.models.CourseModel import CourseModel
from Backend.src.repositories.base_repository import BaseRepository


class CourseRepository(BaseRepository[CourseModel]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, CourseModel)

    def get_by_name(self, name: str) -> CourseModel | None:
        stmt = select(CourseModel).where(CourseModel.name == name)
        return self.session.scalar(stmt)

    def get_by_modality_id(
        self, modality_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseModel]:
        stmt = (
            select(CourseModel)
            .where(CourseModel.modality_id == modality_id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())

    def get_by_teacher_id(
        self, teacher_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseModel]:
        stmt = (
            select(CourseModel)
            .where(CourseModel.teacher_id == teacher_id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())

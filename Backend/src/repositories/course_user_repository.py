from sqlalchemy import func, select
from sqlalchemy.orm import Session

from Backend.src.models.CourseUserModel import CourseUserModel
from Backend.src.repositories.base_repository import BaseRepository


class CourseUserRepository(BaseRepository[CourseUserModel]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, CourseUserModel)

    def get_by_user_id(
        self, user_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseUserModel]:
        stmt = (
            select(CourseUserModel)
            .where(CourseUserModel.user_id == user_id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())

    def get_by_course_id(
        self, course_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseUserModel]:
        stmt = (
            select(CourseUserModel)
            .where(CourseUserModel.course_id == course_id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())

    def get_by_status_id(
        self, inscription_status_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseUserModel]:
        stmt = (
            select(CourseUserModel)
            .where(CourseUserModel.inscription_status_id == inscription_status_id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())

    def get_by_user_and_course(
        self, user_id: int, course_id: int
    ) -> CourseUserModel | None:
        stmt = select(CourseUserModel).where(
            CourseUserModel.user_id == user_id,
            CourseUserModel.course_id == course_id,
        )
        return self.session.scalar(stmt)

    def count_by_course_id(self, course_id: int) -> int:
        stmt = select(func.count(CourseUserModel.id)).where(
            CourseUserModel.course_id == course_id
        )
        return self.session.scalar(stmt) or 0

    def count_by_course_ids(self, course_ids: list[int]) -> dict[int, int]:
        if not course_ids:
            return {}
        stmt = (
            select(CourseUserModel.course_id, func.count(CourseUserModel.id))
            .where(CourseUserModel.course_id.in_(course_ids))
            .group_by(CourseUserModel.course_id)
        )
        return {course_id: count for course_id, count in self.session.execute(stmt).all()}

from abc import ABC, abstractmethod

from Backend.src.dto.course_dto.course_user_schema import (
    CourseUserCreate,
    CourseUserDetailResponse,
    CourseUserResponse,
    CourseUserUpdate,
)


class CourseUserService(ABC):
    @abstractmethod
    def get_by_id(self, enrollment_id: int) -> CourseUserDetailResponse:
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> list[CourseUserResponse]:
        pass

    @abstractmethod
    def get_by_user_id(
        self, user_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseUserDetailResponse]:
        pass

    @abstractmethod
    def get_by_course_id(
        self, course_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseUserDetailResponse]:
        pass

    @abstractmethod
    def create(self, data: CourseUserCreate) -> CourseUserDetailResponse:
        pass

    @abstractmethod
    def update(
        self, enrollment_id: int, data: CourseUserUpdate
    ) -> CourseUserDetailResponse:
        pass

    @abstractmethod
    def delete(self, enrollment_id: int) -> None:
        pass

from abc import ABC, abstractmethod

from Backend.src.dto.course_dto.course_schema import (
    CourseCreate,
    CourseDetailResponse,
    CourseResponse,
    CourseUpdate,
)


class CourseService(ABC):
    @abstractmethod
    def get_by_id(self, course_id: int) -> CourseDetailResponse:
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> list[CourseResponse]:
        pass

    @abstractmethod
    def get_by_modality_id(
        self, modality_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseResponse]:
        pass

    @abstractmethod
    def get_by_teacher_id(
        self, teacher_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseResponse]:
        pass

    @abstractmethod
    def create(self, data: CourseCreate) -> CourseDetailResponse:
        pass

    @abstractmethod
    def update(self, course_id: int, data: CourseUpdate) -> CourseDetailResponse:
        pass

    @abstractmethod
    def delete(self, course_id: int) -> None:
        pass

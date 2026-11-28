from Backend.src.models.CourseModel import CourseModel
from Backend.src.repositories.course_repository import CourseRepository
from Backend.src.repositories.modality_repository import ModalityRepository
from Backend.src.dto.course_dto.course_schema import (
    CourseCreate,
    CourseDetailResponse,
    CourseResponse,
    CourseUpdate,
)
from Backend.src.services.exceptions import NotFoundException
from Backend.src.services.interfaces.course_service import CourseService


class CourseServiceImpl(CourseService):
    def __init__(
        self,
        course_repository: CourseRepository,
        modality_repository: ModalityRepository,
    ) -> None:
        self.course_repository = course_repository
        self.modality_repository = modality_repository

    def get_by_id(self, course_id: int) -> CourseDetailResponse:
        course = self.course_repository.get_by_id(course_id)
        if not course:
            raise NotFoundException(f"Course with id {course_id} not found")
        return CourseDetailResponse.model_validate(course)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[CourseResponse]:
        courses = self.course_repository.get_all(skip=skip, limit=limit)
        return [CourseResponse.model_validate(course) for course in courses]

    def get_by_modality_id(
        self, modality_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseResponse]:
        if not self.modality_repository.get_by_id(modality_id):
            raise NotFoundException(f"Modality with id {modality_id} not found")
        courses = self.course_repository.get_by_modality_id(
            modality_id=modality_id, skip=skip, limit=limit
        )
        return [CourseResponse.model_validate(course) for course in courses]

    def create(self, data: CourseCreate) -> CourseDetailResponse:
        if not self.modality_repository.get_by_id(data.modality_id):
            raise NotFoundException(f"Modality with id {data.modality_id} not found")

        course = self.course_repository.create(CourseModel(**data.model_dump()))
        return CourseDetailResponse.model_validate(course)

    def update(self, course_id: int, data: CourseUpdate) -> CourseDetailResponse:
        course = self.course_repository.get_by_id(course_id)
        if not course:
            raise NotFoundException(f"Course with id {course_id} not found")

        update_data = data.model_dump(exclude_unset=True)
        if "modality_id" in update_data and update_data["modality_id"] is not None:
            if not self.modality_repository.get_by_id(update_data["modality_id"]):
                raise NotFoundException(
                    f"Modality with id {update_data['modality_id']} not found"
                )

        updated = self.course_repository.update(course, update_data)
        return CourseDetailResponse.model_validate(updated)

    def delete(self, course_id: int) -> None:
        course = self.course_repository.get_by_id(course_id)
        if not course:
            raise NotFoundException(f"Course with id {course_id} not found")
        self.course_repository.delete(course)

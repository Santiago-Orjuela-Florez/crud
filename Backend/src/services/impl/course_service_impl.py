from Backend.src.dto.course_dto.course_schema import (
    CourseCreate,
    CourseDetailResponse,
    CourseResponse,
    CourseUpdate,
)
from Backend.src.models.CourseModel import CourseModel
from Backend.src.repositories.course_repository import CourseRepository
from Backend.src.repositories.course_user_repository import CourseUserRepository
from Backend.src.repositories.modality_repository import ModalityRepository
from Backend.src.repositories.user_repository import UserRepository
from Backend.src.services.exceptions import BusinessRuleException, NotFoundException
from Backend.src.services.interfaces.course_service import CourseService


class CourseServiceImpl(CourseService):
    def __init__(
        self,
        course_repository: CourseRepository,
        modality_repository: ModalityRepository,
        user_repository: UserRepository,
        course_user_repository: CourseUserRepository,
    ) -> None:
        self.course_repository = course_repository
        self.modality_repository = modality_repository
        self.user_repository = user_repository
        self.course_user_repository = course_user_repository

    def _validate_teacher(self, teacher_id: int) -> None:
        teacher = self.user_repository.get_by_id(teacher_id)
        if not teacher:
            raise NotFoundException(f"Teacher with id {teacher_id} not found")
        role_name = (teacher.role.name if teacher.role else "").upper()
        if role_name not in {"PROFESOR", "DOCENTE"}:
            raise BusinessRuleException(
                f"User with id {teacher_id} must have role PROFESOR to be assigned as teacher"
            )

    def _to_response_list(self, courses: list[CourseModel]) -> list[CourseResponse]:
        counts = self.course_user_repository.count_by_course_ids(
            [course.id for course in courses]
        )
        results: list[CourseResponse] = []
        for course in courses:
            dto = CourseResponse.model_validate(course)
            dto.enrolled_count = counts.get(course.id, 0)
            results.append(dto)
        return results

    def _to_detail_response(self, course: CourseModel) -> CourseDetailResponse:
        dto = CourseDetailResponse.model_validate(course)
        dto.enrolled_count = self.course_user_repository.count_by_course_id(course.id)
        return dto

    def get_by_id(self, course_id: int) -> CourseDetailResponse:
        course = self.course_repository.get_by_id(course_id)
        if not course:
            raise NotFoundException(f"Course with id {course_id} not found")
        return self._to_detail_response(course)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[CourseResponse]:
        courses = self.course_repository.get_all(skip=skip, limit=limit)
        return self._to_response_list(courses)

    def get_by_modality_id(
        self, modality_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseResponse]:
        if not self.modality_repository.get_by_id(modality_id):
            raise NotFoundException(f"Modality with id {modality_id} not found")
        courses = self.course_repository.get_by_modality_id(
            modality_id=modality_id, skip=skip, limit=limit
        )
        return self._to_response_list(courses)

    def get_by_teacher_id(
        self, teacher_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseResponse]:
        if not self.user_repository.get_by_id(teacher_id):
            raise NotFoundException(f"Teacher with id {teacher_id} not found")
        courses = self.course_repository.get_by_teacher_id(
            teacher_id=teacher_id, skip=skip, limit=limit
        )
        return self._to_response_list(courses)

    def create(self, data: CourseCreate) -> CourseDetailResponse:
        if not self.modality_repository.get_by_id(data.modality_id):
            raise NotFoundException(f"Modality with id {data.modality_id} not found")
        if data.teacher_id is not None:
            self._validate_teacher(data.teacher_id)

        course = self.course_repository.create(CourseModel(**data.model_dump()))
        return self._to_detail_response(course)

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
        if "teacher_id" in update_data and update_data["teacher_id"] is not None:
            self._validate_teacher(update_data["teacher_id"])

        updated = self.course_repository.update(course, update_data)
        return self._to_detail_response(updated)

    def delete(self, course_id: int) -> None:
        course = self.course_repository.get_by_id(course_id)
        if not course:
            raise NotFoundException(f"Course with id {course_id} not found")
        self.course_repository.delete(course)

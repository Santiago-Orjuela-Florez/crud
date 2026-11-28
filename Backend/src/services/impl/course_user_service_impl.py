from Backend.src.models.CourseUserModel import CourseUserModel
from Backend.src.repositories.course_repository import CourseRepository
from Backend.src.repositories.course_user_repository import CourseUserRepository
from Backend.src.repositories.inscription_status_repository import InscriptionStatusRepository
from Backend.src.repositories.user_repository import UserRepository
from Backend.src.dto.course_dto.course_user_schema import (
    CourseUserCreate,
    CourseUserDetailResponse,
    CourseUserResponse,
    CourseUserUpdate,
)
from Backend.src.services.exceptions import (
    BusinessRuleException,
    ConflictException,
    NotFoundException,
)
from Backend.src.services.interfaces.course_user_service import CourseUserService


class CourseUserServiceImpl(CourseUserService):
    def __init__(
        self,
        course_user_repository: CourseUserRepository,
        user_repository: UserRepository,
        course_repository: CourseRepository,
        status_repository: InscriptionStatusRepository,
    ) -> None:
        self.course_user_repository = course_user_repository
        self.user_repository = user_repository
        self.course_repository = course_repository
        self.status_repository = status_repository

    def get_by_id(self, enrollment_id: int) -> CourseUserDetailResponse:
        enrollment = self.course_user_repository.get_by_id(enrollment_id)
        if not enrollment:
            raise NotFoundException(f"Enrollment with id {enrollment_id} not found")
        return CourseUserDetailResponse.model_validate(enrollment)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[CourseUserResponse]:
        enrollments = self.course_user_repository.get_all(skip=skip, limit=limit)
        return [CourseUserResponse.model_validate(e) for e in enrollments]

    def get_by_user_id(
        self, user_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseUserDetailResponse]:
        if not self.user_repository.get_by_id(user_id):
            raise NotFoundException(f"User with id {user_id} not found")
        enrollments = self.course_user_repository.get_by_user_id(
            user_id=user_id, skip=skip, limit=limit
        )
        return [CourseUserDetailResponse.model_validate(e) for e in enrollments]

    def get_by_course_id(
        self, course_id: int, skip: int = 0, limit: int = 100
    ) -> list[CourseUserDetailResponse]:
        if not self.course_repository.get_by_id(course_id):
            raise NotFoundException(f"Course with id {course_id} not found")
        enrollments = self.course_user_repository.get_by_course_id(
            course_id=course_id, skip=skip, limit=limit
        )
        return [CourseUserDetailResponse.model_validate(e) for e in enrollments]

    def create(self, data: CourseUserCreate) -> CourseUserDetailResponse:
        if not self.user_repository.get_by_id(data.user_id):
            raise NotFoundException(f"User with id {data.user_id} not found")

        course = self.course_repository.get_by_id(data.course_id)
        if not course:
            raise NotFoundException(f"Course with id {data.course_id} not found")

        if not self.status_repository.get_by_id(data.inscription_status_id):
            raise NotFoundException(
                f"InscriptionStatus with id {data.inscription_status_id} not found"
            )

        if self.course_user_repository.get_by_user_and_course(
            data.user_id, data.course_id
        ):
            raise ConflictException(
                f"User {data.user_id} is already enrolled in course {data.course_id}"
            )

        enrolled_count = self.course_user_repository.count_by_course_id(data.course_id)
        if enrolled_count >= course.quota:
            raise BusinessRuleException(
                f"Course {data.course_id} has reached its maximum quota ({course.quota})"
            )

        enrollment = self.course_user_repository.create(
            CourseUserModel(**data.model_dump())
        )
        return CourseUserDetailResponse.model_validate(enrollment)

    def update(
        self, enrollment_id: int, data: CourseUserUpdate
    ) -> CourseUserDetailResponse:
        enrollment = self.course_user_repository.get_by_id(enrollment_id)
        if not enrollment:
            raise NotFoundException(f"Enrollment with id {enrollment_id} not found")

        update_data = data.model_dump(exclude_unset=True)
        target_user_id = update_data.get("user_id", enrollment.user_id)
        target_course_id = update_data.get("course_id", enrollment.course_id)

        if "user_id" in update_data and update_data["user_id"] is not None:
            if not self.user_repository.get_by_id(update_data["user_id"]):
                raise NotFoundException(
                    f"User with id {update_data['user_id']} not found"
                )

        target_course = None
        if "course_id" in update_data and update_data["course_id"] is not None:
            target_course = self.course_repository.get_by_id(update_data["course_id"])
            if not target_course:
                raise NotFoundException(
                    f"Course with id {update_data['course_id']} not found"
                )

        if (
            "inscription_status_id" in update_data
            and update_data["inscription_status_id"] is not None
        ):
            if not self.status_repository.get_by_id(
                update_data["inscription_status_id"]
            ):
                raise NotFoundException(
                    f"InscriptionStatus with id {update_data['inscription_status_id']} not found"
                )

        if (target_user_id, target_course_id) != (
            enrollment.user_id,
            enrollment.course_id,
        ):
            if self.course_user_repository.get_by_user_and_course(
                target_user_id, target_course_id
            ):
                raise ConflictException(
                    f"User {target_user_id} is already enrolled in course {target_course_id}"
                )

        if target_course is not None and target_course_id != enrollment.course_id:
            enrolled_count = self.course_user_repository.count_by_course_id(
                target_course_id
            )
            if enrolled_count >= target_course.quota:
                raise BusinessRuleException(
                    f"Course {target_course_id} has reached its maximum quota ({target_course.quota})"
                )

        updated = self.course_user_repository.update(enrollment, update_data)
        return CourseUserDetailResponse.model_validate(updated)

    def delete(self, enrollment_id: int) -> None:
        enrollment = self.course_user_repository.get_by_id(enrollment_id)
        if not enrollment:
            raise NotFoundException(f"Enrollment with id {enrollment_id} not found")
        self.course_user_repository.delete(enrollment)

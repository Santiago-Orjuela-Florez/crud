from fastapi import APIRouter, Depends, Query, status

from Backend.src.dto.course_dto.course_user_schema import (
    CourseUserCreate,
    CourseUserDetailResponse,
    CourseUserResponse,
    CourseUserUpdate,
)
from Backend.src.models.UserModel import UserModel
from Backend.src.routers.dependencies import (
    get_course_service,
    get_course_user_service,
    get_current_user,
    get_inscription_status_service,
    get_user_role_name,
    require_roles,
)
from Backend.src.services.exceptions import ForbiddenException
from Backend.src.services.interfaces.course_service import CourseService
from Backend.src.services.interfaces.course_user_service import CourseUserService
from Backend.src.services.interfaces.inscription_status_service import (
    InscriptionStatusService,
)

router = APIRouter(
    prefix="/enrollments",
    tags=["Enrollments"],
    dependencies=[Depends(get_current_user)],
)


@router.get(
    "/",
    response_model=list[CourseUserResponse],
    dependencies=[Depends(require_roles("ADMIN", "COORDINADOR"))],
)
def list_enrollments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: CourseUserService = Depends(get_course_user_service),
) -> list[CourseUserResponse]:
    return service.get_all(skip=skip, limit=limit)


@router.get("/my", response_model=list[CourseUserDetailResponse])
def list_my_enrollments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: UserModel = Depends(get_current_user),
    service: CourseUserService = Depends(get_course_user_service),
) -> list[CourseUserDetailResponse]:
    return service.get_by_user_id(user_id=current_user.id, skip=skip, limit=limit)


@router.get("/user/{user_id}", response_model=list[CourseUserDetailResponse])
def list_enrollments_by_user(
    user_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: UserModel = Depends(get_current_user),
    service: CourseUserService = Depends(get_course_user_service),
) -> list[CourseUserDetailResponse]:
    role_name = get_user_role_name(current_user)
    if role_name not in {"ADMIN", "COORDINADOR"} and current_user.id != user_id:
        raise ForbiddenException("You can only view your own enrollments")
    return service.get_by_user_id(user_id=user_id, skip=skip, limit=limit)


@router.get("/course/{course_id}", response_model=list[CourseUserDetailResponse])
def list_enrollments_by_course(
    course_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: UserModel = Depends(get_current_user),
    service: CourseUserService = Depends(get_course_user_service),
    course_service: CourseService = Depends(get_course_service),
) -> list[CourseUserDetailResponse]:
    role_name = get_user_role_name(current_user)
    if role_name in {"PROFESOR", "DOCENTE"}:
        course = course_service.get_by_id(course_id)
        if course.teacher_id != current_user.id:
            raise ForbiddenException(
                "Teachers can only view enrollments of their assigned courses"
            )
    elif role_name not in {"ADMIN", "COORDINADOR"}:
        raise ForbiddenException("Students cannot list all enrollments of a course")
    return service.get_by_course_id(course_id=course_id, skip=skip, limit=limit)


@router.get("/{enrollment_id}", response_model=CourseUserDetailResponse)
def get_enrollment(
    enrollment_id: int,
    current_user: UserModel = Depends(get_current_user),
    service: CourseUserService = Depends(get_course_user_service),
    course_service: CourseService = Depends(get_course_service),
) -> CourseUserDetailResponse:
    enrollment = service.get_by_id(enrollment_id)
    role_name = get_user_role_name(current_user)
    if role_name in {"ADMIN", "COORDINADOR"}:
        return enrollment
    if role_name in {"PROFESOR", "DOCENTE"}:
        course = course_service.get_by_id(enrollment.course_id)
        if course.teacher_id == current_user.id:
            return enrollment
    if enrollment.user_id == current_user.id:
        return enrollment
    raise ForbiddenException("You do not have permission to view this enrollment")


@router.post(
    "/", response_model=CourseUserDetailResponse, status_code=status.HTTP_201_CREATED
)
def create_enrollment(
    payload: CourseUserCreate,
    current_user: UserModel = Depends(get_current_user),
    service: CourseUserService = Depends(get_course_user_service),
    status_service: InscriptionStatusService = Depends(get_inscription_status_service),
) -> CourseUserDetailResponse:
    role_name = get_user_role_name(current_user)
    if role_name in {"ADMIN", "COORDINADOR"}:
        return service.create(payload)
    if role_name == "ESTUDIANTE":
        if payload.user_id != current_user.id:
            raise ForbiddenException("Students can only enroll themselves")
        chosen_status = status_service.get_by_id(payload.inscription_status_id)
        if chosen_status.name.upper() != "INSCRITO":
            raise ForbiddenException(
                "Students can only enroll with initial status INSCRITO"
            )
        return service.create(payload)
    raise ForbiddenException("Your role does not have permission to create enrollments")


@router.put("/{enrollment_id}", response_model=CourseUserDetailResponse)
def update_enrollment(
    enrollment_id: int,
    payload: CourseUserUpdate,
    current_user: UserModel = Depends(get_current_user),
    service: CourseUserService = Depends(get_course_user_service),
    course_service: CourseService = Depends(get_course_service),
) -> CourseUserDetailResponse:
    role_name = get_user_role_name(current_user)
    if role_name in {"ADMIN", "COORDINADOR"}:
        return service.update(enrollment_id, payload)
    if role_name in {"PROFESOR", "DOCENTE"}:
        enrollment = service.get_by_id(enrollment_id)
        course = course_service.get_by_id(enrollment.course_id)
        if course.teacher_id != current_user.id:
            raise ForbiddenException(
                "Teachers can only update enrollments in their assigned courses"
            )
        update_fields = payload.model_dump(exclude_unset=True)
        if any(field not in {"inscription_status_id"} for field in update_fields):
            raise ForbiddenException(
                "Teachers can only update the inscription status of an enrollment"
            )
        return service.update(enrollment_id, payload)
    raise ForbiddenException("You do not have permission to update enrollments")


@router.delete("/{enrollment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_enrollment(
    enrollment_id: int,
    current_user: UserModel = Depends(get_current_user),
    service: CourseUserService = Depends(get_course_user_service),
) -> None:
    role_name = get_user_role_name(current_user)
    if role_name in {"ADMIN", "COORDINADOR"}:
        service.delete(enrollment_id)
        return
    if role_name == "ESTUDIANTE":
        enrollment = service.get_by_id(enrollment_id)
        if enrollment.user_id != current_user.id:
            raise ForbiddenException("Students can only cancel their own enrollments")
        current_status = (
            enrollment.inscription_status.name.upper()
            if enrollment.inscription_status
            else ""
        )
        if current_status != "INSCRITO":
            raise ForbiddenException(
                "Only enrollments with status INSCRITO can be cancelled by the student"
            )
        service.delete(enrollment_id)
        return
    raise ForbiddenException("You do not have permission to delete enrollments")

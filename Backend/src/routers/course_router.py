from fastapi import APIRouter, Depends, Query, status

from Backend.src.dto.course_dto.course_schema import (
    CourseCreate,
    CourseDetailResponse,
    CourseResponse,
    CourseUpdate,
)
from Backend.src.models.UserModel import UserModel
from Backend.src.routers.dependencies import (
    get_course_service,
    get_current_user,
    require_roles,
)
from Backend.src.services.interfaces.course_service import CourseService

router = APIRouter(
    prefix="/courses",
    tags=["Courses"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/", response_model=list[CourseResponse])
def list_courses(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    modality_id: int | None = Query(default=None, gt=0),
    teacher_id: int | None = Query(default=None, gt=0),
    mine: bool = Query(default=False),
    current_user: UserModel = Depends(get_current_user),
    service: CourseService = Depends(get_course_service),
) -> list[CourseResponse]:
    if mine:
        return service.get_by_teacher_id(
            teacher_id=current_user.id, skip=skip, limit=limit
        )
    if teacher_id is not None:
        return service.get_by_teacher_id(
            teacher_id=teacher_id, skip=skip, limit=limit
        )
    if modality_id is not None:
        return service.get_by_modality_id(
            modality_id=modality_id, skip=skip, limit=limit
        )
    return service.get_all(skip=skip, limit=limit)


@router.get("/{course_id}", response_model=CourseDetailResponse)
def get_course(
    course_id: int,
    service: CourseService = Depends(get_course_service),
) -> CourseDetailResponse:
    return service.get_by_id(course_id)


@router.post(
    "/",
    response_model=CourseDetailResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN", "COORDINADOR"))],
)
def create_course(
    payload: CourseCreate,
    service: CourseService = Depends(get_course_service),
) -> CourseDetailResponse:
    return service.create(payload)


@router.put(
    "/{course_id}",
    response_model=CourseDetailResponse,
    dependencies=[Depends(require_roles("ADMIN", "COORDINADOR"))],
)
def update_course(
    course_id: int,
    payload: CourseUpdate,
    service: CourseService = Depends(get_course_service),
) -> CourseDetailResponse:
    return service.update(course_id, payload)


@router.delete(
    "/{course_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("ADMIN", "COORDINADOR"))],
)
def delete_course(
    course_id: int,
    service: CourseService = Depends(get_course_service),
) -> None:
    service.delete(course_id)

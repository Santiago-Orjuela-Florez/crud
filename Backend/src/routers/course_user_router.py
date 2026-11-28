from fastapi import APIRouter, Depends, Query, status

from Backend.src.routers.dependencies import get_course_user_service, get_current_user
from Backend.src.dto.course_dto.course_user_schema import (
    CourseUserCreate,
    CourseUserDetailResponse,
    CourseUserResponse,
    CourseUserUpdate,
)
from Backend.src.services.interfaces.course_user_service import CourseUserService

router = APIRouter(prefix="/enrollments", tags=["Enrollments"],dependencies=[Depends(get_current_user)],)


@router.get("/", response_model=list[CourseUserResponse])
def list_enrollments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: CourseUserService = Depends(get_course_user_service),
) -> list[CourseUserResponse]:
    return service.get_all(skip=skip, limit=limit)


@router.get("/user/{user_id}", response_model=list[CourseUserDetailResponse])
def list_enrollments_by_user(
    user_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: CourseUserService = Depends(get_course_user_service),
) -> list[CourseUserDetailResponse]:
    return service.get_by_user_id(user_id=user_id, skip=skip, limit=limit)


@router.get("/course/{course_id}", response_model=list[CourseUserDetailResponse])
def list_enrollments_by_course(
    course_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: CourseUserService = Depends(get_course_user_service),
) -> list[CourseUserDetailResponse]:
    return service.get_by_course_id(course_id=course_id, skip=skip, limit=limit)


@router.get("/{enrollment_id}", response_model=CourseUserDetailResponse)
def get_enrollment(
    enrollment_id: int,
    service: CourseUserService = Depends(get_course_user_service),
) -> CourseUserDetailResponse:
    return service.get_by_id(enrollment_id)


@router.post(
    "/", response_model=CourseUserDetailResponse, status_code=status.HTTP_201_CREATED
)
def create_enrollment(
    payload: CourseUserCreate,
    service: CourseUserService = Depends(get_course_user_service),
) -> CourseUserDetailResponse:
    return service.create(payload)


@router.put("/{enrollment_id}", response_model=CourseUserDetailResponse)
def update_enrollment(
    enrollment_id: int,
    payload: CourseUserUpdate,
    service: CourseUserService = Depends(get_course_user_service),
) -> CourseUserDetailResponse:
    return service.update(enrollment_id, payload)


@router.delete("/{enrollment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_enrollment(
    enrollment_id: int,
    service: CourseUserService = Depends(get_course_user_service),
) -> None:
    service.delete(enrollment_id)

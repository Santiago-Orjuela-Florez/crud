from fastapi import APIRouter, Depends

from Backend.src.dto.course_dto.report_schema import (
    CoursesByModalityReport,
    EnrollmentsByModalityReport,
    StudentsByCourseStatusReport,
)
from Backend.src.routers.dependencies import get_report_service, require_roles
from Backend.src.services.interfaces.report_service import ReportService

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
    dependencies=[Depends(require_roles("ADMIN"))],
)


@router.get("/courses-by-modality", response_model=list[CoursesByModalityReport])
def courses_by_modality(
    service: ReportService = Depends(get_report_service),
) -> list[CoursesByModalityReport]:
    return service.get_courses_by_modality()


@router.get(
    "/enrollments-by-modality", response_model=list[EnrollmentsByModalityReport]
)
def enrollments_by_modality(
    service: ReportService = Depends(get_report_service),
) -> list[EnrollmentsByModalityReport]:
    return service.get_enrollments_by_modality()


@router.get(
    "/students-by-course-status", response_model=list[StudentsByCourseStatusReport]
)
def students_by_course_status(
    service: ReportService = Depends(get_report_service),
) -> list[StudentsByCourseStatusReport]:
    return service.get_students_by_course_and_status()

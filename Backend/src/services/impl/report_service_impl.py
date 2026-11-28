from Backend.src.dto.course_dto.report_schema import (
    CoursesByModalityReport,
    EnrollmentsByModalityReport,
    StudentsByCourseStatusReport,
)
from Backend.src.repositories.report_repository import ReportRepository
from Backend.src.services.interfaces.report_service import ReportService


class ReportServiceImpl(ReportService):
    def __init__(self, report_repository: ReportRepository) -> None:
        self.report_repository = report_repository

    def get_courses_by_modality(self) -> list[CoursesByModalityReport]:
        rows = self.report_repository.get_courses_by_modality()
        return [CoursesByModalityReport.model_validate(row) for row in rows]

    def get_enrollments_by_modality(self) -> list[EnrollmentsByModalityReport]:
        rows = self.report_repository.get_enrollments_by_modality()
        return [EnrollmentsByModalityReport.model_validate(row) for row in rows]

    def get_students_by_course_and_status(self) -> list[StudentsByCourseStatusReport]:
        rows = self.report_repository.get_students_by_course_and_status()
        return [StudentsByCourseStatusReport.model_validate(row) for row in rows]

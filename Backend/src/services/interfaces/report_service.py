from abc import ABC, abstractmethod

from Backend.src.dto.course_dto.report_schema import (
    CoursesByModalityReport,
    EnrollmentsByModalityReport,
    StudentsByCourseStatusReport,
)


class ReportService(ABC):
    @abstractmethod
    def get_courses_by_modality(self) -> list[CoursesByModalityReport]:
        pass

    @abstractmethod
    def get_enrollments_by_modality(self) -> list[EnrollmentsByModalityReport]:
        pass

    @abstractmethod
    def get_students_by_course_and_status(self) -> list[StudentsByCourseStatusReport]:
        pass

from pydantic import BaseModel


class CoursesByModalityReport(BaseModel):
    modality_id: int
    modality: str
    total_courses: int


class EnrollmentsByModalityReport(BaseModel):
    modality_id: int
    modality: str
    total_enrollments: int


class StudentsByCourseStatusReport(BaseModel):
    course_id: int
    course_name: str
    inscription_status: str
    total_students: int

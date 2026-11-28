export interface CoursesByModalityReport {
  modality_id: number;
  modality: string;
  total_courses: number;
}

export interface EnrollmentsByModalityReport {
  modality_id: number;
  modality: string;
  total_enrollments: number;
}

export interface StudentsByCourseStatusReport {
  course_id: number;
  course_name: string;
  inscription_status: string;
  total_students: number;
}

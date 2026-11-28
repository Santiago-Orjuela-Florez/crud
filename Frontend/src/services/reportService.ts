import { httpClient } from "../api/httpClient";
import {
  CoursesByModalityReport,
  EnrollmentsByModalityReport,
  StudentsByCourseStatusReport,
} from "../types";

export const reportService = {
  async getCoursesByModality(): Promise<CoursesByModalityReport[]> {
    const { data } = await httpClient.get<CoursesByModalityReport[]>(
      "/reports/courses-by-modality"
    );
    return data;
  },

  async getEnrollmentsByModality(): Promise<EnrollmentsByModalityReport[]> {
    const { data } = await httpClient.get<EnrollmentsByModalityReport[]>(
      "/reports/enrollments-by-modality"
    );
    return data;
  },

  async getStudentsByCourseStatus(): Promise<StudentsByCourseStatusReport[]> {
    const { data } = await httpClient.get<StudentsByCourseStatusReport[]>(
      "/reports/students-by-course-status"
    );
    return data;
  },
};

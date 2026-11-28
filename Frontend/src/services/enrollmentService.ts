import { httpClient } from "../api/httpClient";
import {
  Enrollment,
  EnrollmentCreate,
  EnrollmentDetail,
  EnrollmentUpdate,
} from "../types";

export const enrollmentService = {
  async getAll(): Promise<Enrollment[]> {
    const { data } = await httpClient.get<Enrollment[]>("/enrollments/");
    return data;
  },

  async getMine(): Promise<EnrollmentDetail[]> {
    const { data } = await httpClient.get<EnrollmentDetail[]>("/enrollments/my");
    return data;
  },

  async getByCourse(courseId: number): Promise<EnrollmentDetail[]> {
    const { data } = await httpClient.get<EnrollmentDetail[]>(
      `/enrollments/course/${courseId}`
    );
    return data;
  },

  async getByUser(userId: number): Promise<EnrollmentDetail[]> {
    const { data } = await httpClient.get<EnrollmentDetail[]>(
      `/enrollments/user/${userId}`
    );
    return data;
  },

  async create(payload: EnrollmentCreate): Promise<EnrollmentDetail> {
    const { data } = await httpClient.post<EnrollmentDetail>("/enrollments/", payload);
    return data;
  },

  async update(
    enrollmentId: number,
    payload: EnrollmentUpdate
  ): Promise<EnrollmentDetail> {
    const { data } = await httpClient.put<EnrollmentDetail>(
      `/enrollments/${enrollmentId}`,
      payload
    );
    return data;
  },

  async remove(enrollmentId: number): Promise<void> {
    await httpClient.delete(`/enrollments/${enrollmentId}`);
  },
};

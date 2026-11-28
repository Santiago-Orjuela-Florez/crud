import { httpClient } from "../api/httpClient";
import { Course, CourseCreate, CourseDetail, CourseUpdate } from "../types";

export interface CourseFilterParams {
  modalityId?: number;
  teacherId?: number;
  mine?: boolean;
}

export const courseService = {
  async getAll(filters?: CourseFilterParams): Promise<Course[]> {
    const params: Record<string, number | boolean> = {};
    if (filters?.modalityId) params.modality_id = filters.modalityId;
    if (filters?.teacherId) params.teacher_id = filters.teacherId;
    if (filters?.mine) params.mine = true;
    const { data } = await httpClient.get<Course[]>("/courses/", {
      params: Object.keys(params).length > 0 ? params : undefined,
    });
    return data;
  },

  async getById(courseId: number): Promise<CourseDetail> {
    const { data } = await httpClient.get<CourseDetail>(`/courses/${courseId}`);
    return data;
  },

  async create(payload: CourseCreate): Promise<CourseDetail> {
    const { data } = await httpClient.post<CourseDetail>("/courses/", payload);
    return data;
  },

  async update(courseId: number, payload: CourseUpdate): Promise<CourseDetail> {
    const { data } = await httpClient.put<CourseDetail>(`/courses/${courseId}`, payload);
    return data;
  },

  async remove(courseId: number): Promise<void> {
    await httpClient.delete(`/courses/${courseId}`);
  },
};

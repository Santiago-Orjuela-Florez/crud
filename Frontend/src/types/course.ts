import { Modality } from "./catalog";

export interface CourseTeacherSummary {
  id: number;
  first_name: string;
  last_name: string;
  email: string;
}

export interface Course {
  id: number;
  name: string;
  modality_id: number;
  teacher_id: number | null;
  teacher: CourseTeacherSummary | null;
  duration: number;
  quota: number;
  enrolled_count: number;
  created_at: string;
  updated_at: string;
}

export interface CourseDetail extends Course {
  modality: Modality | null;
}

export interface CourseCreate {
  name: string;
  modality_id: number;
  teacher_id?: number | null;
  duration: number;
  quota: number;
}

export interface CourseUpdate {
  name?: string;
  modality_id?: number;
  teacher_id?: number | null;
  duration?: number;
  quota?: number;
}

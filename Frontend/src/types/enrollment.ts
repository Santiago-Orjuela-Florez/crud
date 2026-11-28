import { InscriptionStatus } from "./catalog";
import { Course } from "./course";
import { User } from "./user";

export interface Enrollment {
  id: number;
  user_id: number;
  course_id: number;
  inscription_status_id: number;
  created_at: string;
  updated_at: string;
}

export interface EnrollmentDetail extends Enrollment {
  user: User | null;
  course: Course | null;
  inscription_status: InscriptionStatus | null;
}

export interface EnrollmentCreate {
  user_id: number;
  course_id: number;
  inscription_status_id: number;
}

export interface EnrollmentUpdate {
  user_id?: number;
  course_id?: number;
  inscription_status_id?: number;
}

import { Role } from "./catalog";

export interface User {
  id: number;
  first_name: string;
  last_name: string;
  email: string;
  phone: string | null;
  role_id: number;
  verified_email_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface UserDetail extends User {
  role: Role | null;
}

export interface UserCreate {
  first_name: string;
  last_name: string;
  email: string;
  phone?: string | null;
  role_id: number;
  password: string;
}

export interface UserUpdate {
  first_name?: string;
  last_name?: string;
  email?: string;
  phone?: string | null;
  role_id?: number;
}

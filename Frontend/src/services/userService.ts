import { httpClient } from "../api/httpClient";
import { User, UserCreate, UserDetail, UserUpdate } from "../types";

export const userService = {
  async getAll(roleId?: number): Promise<User[]> {
    const params = roleId ? { role_id: roleId } : undefined;
    const { data } = await httpClient.get<User[]>("/users/", { params });
    return data;
  },

  async getById(userId: number): Promise<UserDetail> {
    const { data } = await httpClient.get<UserDetail>(`/users/${userId}`);
    return data;
  },

  async create(payload: UserCreate): Promise<UserDetail> {
    const { data } = await httpClient.post<UserDetail>("/users/", payload);
    return data;
  },

  async update(userId: number, payload: UserUpdate): Promise<UserDetail> {
    const { data } = await httpClient.put<UserDetail>(`/users/${userId}`, payload);
    return data;
  },

  async remove(userId: number): Promise<void> {
    await httpClient.delete(`/users/${userId}`);
  },
};

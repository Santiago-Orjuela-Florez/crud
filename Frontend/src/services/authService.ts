import { httpClient } from "../api/httpClient";
import { LoginRequest, LoginResponse, UserDetail } from "../types";

export const authService = {
  async login(payload: LoginRequest): Promise<LoginResponse> {
    const { data } = await httpClient.post<LoginResponse>("/auth/login", payload);
    return data;
  },

  async me(): Promise<UserDetail> {
    const { data } = await httpClient.get<UserDetail>("/auth/me");
    return data;
  },

  async logout(): Promise<void> {
    await httpClient.post("/auth/logout");
  },
};

import axios from "axios";
import { clearToken, getStoredToken } from "../utils/tokenStorage";

const baseURL = process.env.REACT_APP_API_URL || "/api/v1";

export const httpClient = axios.create({
  baseURL,
  headers: {
    "Content-Type": "application/json",
  },
});

httpClient.interceptors.request.use((config) => {
  const token = getStoredToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

httpClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const url: string = error.config?.url ?? "";
      if (!url.includes("/auth/login")) {
        clearToken();
        window.dispatchEvent(new Event("aulagest:unauthorized"));
      }
    }
    return Promise.reject(error);
  }
);

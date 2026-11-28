import React, { createContext, useCallback, useEffect, useState } from "react";
import { authService } from "../services/authService";
import { LoginRequest, UserDetail } from "../types";
import { clearToken, getStoredToken, saveToken } from "../utils/tokenStorage";

export interface AuthContextValue {
  user: UserDetail | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  login: (credentials: LoginRequest, remember: boolean) => Promise<void>;
  logout: () => Promise<void>;
}

export const AuthContext = createContext<AuthContextValue | undefined>(undefined);

interface AuthProviderProps {
  children: React.ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [token, setToken] = useState<string | null>(() => getStoredToken());
  const [user, setUser] = useState<UserDetail | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const loadSession = useCallback(async () => {
    const existingToken = getStoredToken();
    if (!existingToken) {
      setToken(null);
      setUser(null);
      setLoading(false);
      return;
    }

    try {
      const profile = await authService.me();
      setToken(existingToken);
      setUser(profile);
    } catch {
      clearToken();
      setToken(null);
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSession();
  }, [loadSession]);

  useEffect(() => {
    const handleUnauthorized = () => {
      setToken(null);
      setUser(null);
    };
    window.addEventListener("aulagest:unauthorized", handleUnauthorized);
    return () => {
      window.removeEventListener("aulagest:unauthorized", handleUnauthorized);
    };
  }, []);

  const login = useCallback(async (credentials: LoginRequest, remember: boolean) => {
    const response = await authService.login(credentials);
    saveToken(response.access_token, remember);
    setToken(response.access_token);
    const profile = await authService.me();
    setUser(profile);
  }, []);

  const logout = useCallback(async () => {
    try {
      await authService.logout();
    } catch {
      // Ignorar si el token ya expiró
    } finally {
      clearToken();
      setToken(null);
      setUser(null);
    }
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: Boolean(token && user),
        loading,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

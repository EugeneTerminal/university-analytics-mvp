import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

import { meRequest, loginRequest } from "../api/auth";
import type { AuthUser } from "../types";

interface AuthContextValue {
  user: AuthUser | null;
  token: string | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [token, setToken] = useState<string | null>(localStorage.getItem("uaa_token"));
  const [loading, setLoading] = useState(Boolean(token));

  useEffect(() => {
    async function loadUser() {
      if (!token) {
        setLoading(false);
        return;
      }
      try {
        const profile = await meRequest();
        setUser(profile);
      } catch {
        localStorage.removeItem("uaa_token");
        setToken(null);
        setUser(null);
      } finally {
        setLoading(false);
      }
    }
    loadUser();
  }, [token]);

  const value: AuthContextValue = {
    user,
    token,
    loading,
    async login(email: string, password: string) {
      const response = await loginRequest(email, password);
      localStorage.setItem("uaa_token", response.access_token);
      setToken(response.access_token);
      setUser(response.user);
    },
    logout() {
      localStorage.removeItem("uaa_token");
      setToken(null);
      setUser(null);
    }
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return context;
}

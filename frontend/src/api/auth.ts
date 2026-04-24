import { apiClient } from "./client";
import type { TokenResponse, AuthUser } from "../types";

export async function loginRequest(email: string, password: string) {
  const response = await apiClient.post<TokenResponse>("/auth/login", { email, password });
  return response.data;
}

export async function meRequest() {
  const response = await apiClient.get<AuthUser>("/auth/me");
  return response.data;
}

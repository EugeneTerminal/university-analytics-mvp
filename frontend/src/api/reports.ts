import { apiClient } from "./client";
import type { Report } from "../types";

export async function createReportFromAnalysis(analysisRunId: number) {
  const response = await apiClient.post<Report>(`/reports/from-analysis/${analysisRunId}`);
  return response.data;
}

export async function fetchReports() {
  const response = await apiClient.get<Report[]>("/reports");
  return response.data;
}

export async function fetchReport(id: number) {
  const response = await apiClient.get<Report>(`/reports/${id}`);
  return response.data;
}

export async function updateReport(id: number, payload: { title?: string; status?: string; content_json: Record<string, unknown> }) {
  const response = await apiClient.put<Report>(`/reports/${id}`, payload);
  return response.data;
}

export async function approveReport(id: number) {
  const response = await apiClient.post<Report>(`/reports/${id}/approve`);
  return response.data;
}

export async function createNewReportVersion(id: number) {
  const response = await apiClient.post<Report>(`/reports/${id}/new-version`);
  return response.data;
}

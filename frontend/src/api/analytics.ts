import { apiClient } from "./client";
import type { AnalyticsOptions, AnalysisRun, AnalysisType, ChartModel } from "../types";

export async function fetchAnalyticsOptions() {
  const response = await apiClient.get<AnalyticsOptions>("/analytics/options");
  return response.data;
}

export async function runAnalysis(payload: {
  dataset_id: number;
  analysis_type: AnalysisType;
  parameters_json: Record<string, unknown>;
}) {
  const response = await apiClient.post<AnalysisRun>("/analytics/run", payload);
  return response.data;
}

export async function fetchAnalysisRun(id: number) {
  const response = await apiClient.get<AnalysisRun>(`/analytics/runs/${id}`);
  return response.data;
}

export async function fetchAnalysisCharts(id: number) {
  const response = await apiClient.get<ChartModel[]>(`/analytics/runs/${id}/charts`);
  return response.data;
}

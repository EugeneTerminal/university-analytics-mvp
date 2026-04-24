import { apiClient } from "./client";
import type { AiExplanation } from "../types";

export async function explainAnalysis(analysisRunId: number) {
  const response = await apiClient.post<AiExplanation>(`/ai/explain-analysis/${analysisRunId}`);
  return response.data;
}

export async function explainChart(chartId: number) {
  const response = await apiClient.post<AiExplanation>(`/ai/explain-chart/${chartId}`);
  return response.data;
}

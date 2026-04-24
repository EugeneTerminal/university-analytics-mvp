import { apiClient } from "./client";
import type { Dataset, DatasetPreview } from "../types";

export async function uploadDataset(file: File, title?: string) {
  const formData = new FormData();
  formData.append("file", file);
  if (title) {
    formData.append("title", title);
  }
  const response = await apiClient.post<Dataset>("/datasets/upload", formData);
  return response.data;
}

export async function fetchDatasets() {
  const response = await apiClient.get<Dataset[]>("/datasets");
  return response.data;
}

export async function fetchDataset(id: number) {
  const response = await apiClient.get<Dataset>(`/datasets/${id}`);
  return response.data;
}

export async function fetchDatasetPreview(id: number) {
  const response = await apiClient.get<DatasetPreview>(`/datasets/${id}/preview`);
  return response.data;
}

export async function fetchDatasetValidation(id: number) {
  const response = await apiClient.get<{ dataset_id: number; validation_summary: Record<string, unknown> }>(
    `/datasets/${id}/validation`
  );
  return response.data;
}

export async function verifyDataset(id: number) {
  const response = await apiClient.post(`/datasets/${id}/verify`);
  return response.data;
}

export async function rejectDataset(id: number) {
  const response = await apiClient.post(`/datasets/${id}/reject`);
  return response.data;
}

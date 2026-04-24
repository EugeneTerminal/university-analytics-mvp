export type UserRole = "admin" | "analyst" | "manager";

export type DatasetStatus =
  | "uploaded"
  | "validation_failed"
  | "verified"
  | "rejected"
  | "ready_for_analysis"
  | "analyzed"
  | "archived";

export type AnalysisType =
  | "aggregation"
  | "dynamics"
  | "comparison"
  | "deviations"
  | "kpi"
  | "mixed";

export type ChartType = "line" | "bar" | "pie" | "table" | "kpi";

export type ReportStatus = "draft" | "reviewed" | "approved" | "archived";

export interface AuthUser {
  id: number;
  email: string;
  role: UserRole;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: AuthUser;
}

export interface DatasetTable {
  id: number;
  name: string;
  schema_json: {
    fields: Array<{
      name: string;
      dtype: string;
      nullable: boolean;
      sample_values: unknown[];
    }>;
  };
  preview_json: Array<Record<string, unknown>>;
}

export interface Dataset {
  id: number;
  title: string;
  source_id: number;
  uploaded_by: number;
  status: DatasetStatus;
  period_start: string | null;
  period_end: string | null;
  original_filename: string;
  row_count: number;
  validation_summary: Record<string, unknown>;
  created_at: string;
  tables: DatasetTable[];
}

export interface DatasetPreview {
  dataset_id: number;
  preview: Array<Record<string, unknown>>;
  schema: {
    fields: Array<{
      name: string;
      dtype: string;
      nullable: boolean;
      sample_values: unknown[];
    }>;
  };
  row_count: number;
}

export interface AnalysisRun {
  id: number;
  dataset_id: number;
  created_by: number;
  analysis_type: AnalysisType;
  parameters_json: Record<string, unknown>;
  status: string;
  result_json: Record<string, unknown> | null;
  created_at: string;
}

export interface ChartModel {
  id: number;
  analysis_run_id: number;
  chart_type: ChartType;
  title: string;
  data_json: Array<Record<string, unknown>> | Record<string, unknown>;
  config_json: Record<string, unknown>;
}

export interface AiExplanation {
  id: number;
  analysis_run_id: number;
  chart_id: number | null;
  prompt_json: Record<string, unknown>;
  explanation_text: string;
  status: string;
  created_at: string;
}

export interface Report {
  id: number;
  title: string;
  dataset_id: number;
  analysis_run_id: number;
  created_by: number;
  status: ReportStatus;
  version: number;
  content_json: Record<string, unknown>;
  created_at: string;
}

export interface AnalyticsOptions {
  analysis_types: AnalysisType[];
  filters: Record<string, unknown>;
  notes: string[];
}

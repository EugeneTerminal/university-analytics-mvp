import { Navigate, Route, Routes } from "react-router-dom";

import { AppLayout } from "../components/AppLayout";
import { ProtectedRoute } from "../components/ProtectedRoute";
import { AdminPage } from "../pages/AdminPage";
import { AnalysisResultPage } from "../pages/AnalysisResultPage";
import { AnalysisSetupPage } from "../pages/AnalysisSetupPage";
import { DashboardPage } from "../pages/DashboardPage";
import { DatasetPreviewPage } from "../pages/DatasetPreviewPage";
import { DatasetUploadPage } from "../pages/DatasetUploadPage";
import { LoginPage } from "../pages/LoginPage";
import { ReportEditorPage } from "../pages/ReportEditorPage";
import { ReportsArchivePage } from "../pages/ReportsArchivePage";

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/datasets/:datasetId" element={<DatasetPreviewPage />} />
          <Route path="/reports" element={<ReportsArchivePage />} />
          <Route path="/reports/:reportId/edit" element={<ReportEditorPage />} />
        </Route>
      </Route>
      <Route element={<ProtectedRoute allowedRoles={["admin", "analyst"]} />}>
        <Route element={<AppLayout />}>
          <Route path="/datasets/upload" element={<DatasetUploadPage />} />
          <Route path="/analysis/setup/:datasetId" element={<AnalysisSetupPage />} />
          <Route path="/analysis/results/:analysisRunId" element={<AnalysisResultPage />} />
        </Route>
      </Route>
      <Route element={<ProtectedRoute allowedRoles={["admin"]} />}>
        <Route element={<AppLayout />}>
          <Route path="/admin" element={<AdminPage />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

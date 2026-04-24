import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { explainAnalysis } from "../api/ai";
import { fetchAnalysisCharts, fetchAnalysisRun } from "../api/analytics";
import { createReportFromAnalysis } from "../api/reports";
import { useAuth } from "../components/AuthProvider";
import { ProcessStepper } from "../components/ProcessStepper";
import { StatusCard } from "../components/StatusCard";
import { ChartRenderer } from "../widgets/ChartRenderer";
import type { AiExplanation, AnalysisRun, ChartModel } from "../types";

export function AnalysisResultPage() {
  const { analysisRunId } = useParams();
  const id = Number(analysisRunId);
  const navigate = useNavigate();
  const { user } = useAuth();
  const [analysis, setAnalysis] = useState<AnalysisRun | null>(null);
  const [charts, setCharts] = useState<ChartModel[]>([]);
  const [explanation, setExplanation] = useState<AiExplanation | null>(null);
  const canEdit = user?.role === "admin" || user?.role === "analyst";

  useEffect(() => {
    if (!id) return;
    fetchAnalysisRun(id).then(setAnalysis).catch(() => setAnalysis(null));
    fetchAnalysisCharts(id).then(setCharts).catch(() => setCharts([]));
  }, [id]);

  async function handleExplain() {
    const result = await explainAnalysis(id);
    setExplanation(result);
  }

  async function handleCreateReport() {
    const report = await createReportFromAnalysis(id);
    navigate(`/reports/${report.id}/edit`);
  }

  if (!analysis) {
    return <div className="page-shell">Loading analysis results...</div>;
  }

  return (
    <div className="page-shell">
      <div className="page-hero">
        <div>
          <p className="eyebrow">Step 4</p>
          <h2>Analysis results</h2>
          <p className="muted">Analysis type: {analysis.analysis_type}. Generated charts and aggregated summaries are ready for review.</p>
        </div>
        <div className="action-row">
          <button className="secondary-button" type="button" onClick={handleExplain} disabled={!canEdit}>
            Generate explanation
          </button>
          <button className="primary-button" type="button" onClick={handleCreateReport} disabled={!canEdit}>
            Create report draft
          </button>
        </div>
      </div>

      <ProcessStepper activeStep={3} />

      <div className="status-grid">
        <StatusCard title="Run ID" value={analysis.id} />
        <StatusCard title="Charts" value={charts.length} accent="green" />
        <StatusCard title="Status" value={analysis.status} accent="orange" />
      </div>

      <section className="panel">
        <h3>Result JSON</h3>
        <pre className="json-box">{JSON.stringify(analysis.result_json, null, 2)}</pre>
      </section>

      <div className="chart-grid">
        {charts.map((chart) => (
          <ChartRenderer key={chart.id} chart={chart} />
        ))}
      </div>

      <section className="panel">
        <h3>AI explanation</h3>
        <p className="muted">
          {explanation?.explanation_text ??
            "Generate a mock explanation to produce a management-friendly narrative based on aggregated analysis outputs."}
        </p>
      </section>
    </div>
  );
}

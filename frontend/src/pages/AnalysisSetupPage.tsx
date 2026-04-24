import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { fetchAnalyticsOptions, runAnalysis } from "../api/analytics";
import { fetchDataset } from "../api/datasets";
import { ProcessStepper } from "../components/ProcessStepper";
import type { AnalysisType, AnalyticsOptions, Dataset } from "../types";

export function AnalysisSetupPage() {
  const { datasetId } = useParams();
  const id = Number(datasetId);
  const navigate = useNavigate();
  const [dataset, setDataset] = useState<Dataset | null>(null);
  const [options, setOptions] = useState<AnalyticsOptions | null>(null);
  const [analysisType, setAnalysisType] = useState<AnalysisType>("aggregation");
  const [form, setForm] = useState({
    period_start: "",
    period_end: "",
    department: "",
    activity_type: "",
    indicator_name: "",
    deviation_threshold: "20"
  });

  useEffect(() => {
    if (!id) return;
    fetchDataset(id).then(setDataset).catch(() => setDataset(null));
    fetchAnalyticsOptions().then(setOptions).catch(() => setOptions(null));
  }, [id]);

  async function handleRun() {
    const parameters = {
      ...form,
      deviation_threshold: Number(form.deviation_threshold)
    };
    const analysis = await runAnalysis({
      dataset_id: id,
      analysis_type: analysisType,
      parameters_json: parameters
    });
    navigate(`/analysis/results/${analysis.id}`);
  }

  if (!dataset || !options) {
    return <div className="page-shell">Loading analysis configuration...</div>;
  }

  return (
    <div className="page-shell">
      <div className="page-hero">
        <div>
          <p className="eyebrow">Step 3</p>
          <h2>Configure analysis</h2>
          <p className="muted">Dataset: {dataset.title}. Keep filters empty to run a broader demo analysis.</p>
        </div>
      </div>

      <ProcessStepper activeStep={2} />

      <section className="panel form-panel">
        <label>
          Analysis type
          <select value={analysisType} onChange={(event) => setAnalysisType(event.target.value as AnalysisType)}>
            {options.analysis_types.map((option) => (
              <option value={option} key={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
        <div className="form-grid two-up">
          <label>
            Period start
            <input value={form.period_start} onChange={(event) => setForm((prev) => ({ ...prev, period_start: event.target.value }))} placeholder="2024-Q1" />
          </label>
          <label>
            Period end
            <input value={form.period_end} onChange={(event) => setForm((prev) => ({ ...prev, period_end: event.target.value }))} placeholder="2024-Q4" />
          </label>
          <label>
            Department
            <input value={form.department} onChange={(event) => setForm((prev) => ({ ...prev, department: event.target.value }))} placeholder="Engineering" />
          </label>
          <label>
            Activity type
            <input value={form.activity_type} onChange={(event) => setForm((prev) => ({ ...prev, activity_type: event.target.value }))} placeholder="finance" />
          </label>
          <label>
            Indicator name
            <input value={form.indicator_name} onChange={(event) => setForm((prev) => ({ ...prev, indicator_name: event.target.value }))} placeholder="income" />
          </label>
          <label>
            Deviation threshold %
            <input
              value={form.deviation_threshold}
              onChange={(event) => setForm((prev) => ({ ...prev, deviation_threshold: event.target.value }))}
              type="number"
              min="0"
            />
          </label>
        </div>
        <button className="primary-button" type="button" onClick={handleRun}>
          Run analysis
        </button>
      </section>

      <section className="panel">
        <h3>Analytics notes</h3>
        <div className="list-grid">
          {options.notes.map((note) => (
            <div key={note} className="list-item">
              <span>{note}</span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

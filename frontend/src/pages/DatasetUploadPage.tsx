import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { fetchDatasets, uploadDataset } from "../api/datasets";
import { ProcessStepper } from "../components/ProcessStepper";
import type { Dataset } from "../types";

export function DatasetUploadPage() {
  const [title, setTitle] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    fetchDatasets().then(setDatasets).catch(() => setDatasets([]));
  }, []);

  async function handleUpload() {
    if (!file) {
      setError("Choose a CSV, XLSX or JSON file.");
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      const dataset = await uploadDataset(file, title || undefined);
      navigate(`/datasets/${dataset.id}`);
    } catch {
      setError("Upload failed. Check file format and backend availability.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page-shell">
      <div className="page-hero">
        <div>
          <p className="eyebrow">Step 1</p>
          <h2>Upload a dataset</h2>
          <p className="muted">The MVP accepts CSV, XLSX and JSON. Validation summary and preview are generated automatically.</p>
        </div>
      </div>

      <ProcessStepper activeStep={0} />

      <section className="panel form-panel">
        <label>
          Dataset title
          <input value={title} onChange={(event) => setTitle(event.target.value)} placeholder="University indicators Q1" />
        </label>
        <label>
          File
          <input type="file" accept=".csv,.xlsx,.json" onChange={(event) => setFile(event.target.files?.[0] ?? null)} />
        </label>
        {error ? <div className="inline-error">{error}</div> : null}
        <button className="primary-button" type="button" onClick={handleUpload} disabled={submitting}>
          {submitting ? "Uploading..." : "Upload dataset"}
        </button>
      </section>

      <section className="panel">
        <h3>Recent uploads</h3>
        <div className="list-grid">
          {datasets.slice(0, 8).map((dataset) => (
            <button className="list-item list-button" key={dataset.id} onClick={() => navigate(`/datasets/${dataset.id}`)} type="button">
              <strong>{dataset.title}</strong>
              <span>{dataset.status}</span>
            </button>
          ))}
        </div>
      </section>
    </div>
  );
}

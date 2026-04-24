import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { fetchDataset, fetchDatasetPreview, fetchDatasetValidation, rejectDataset, verifyDataset } from "../api/datasets";
import { useAuth } from "../components/AuthProvider";
import { DataPreviewTable } from "../components/DataPreviewTable";
import { ProcessStepper } from "../components/ProcessStepper";
import { StatusCard } from "../components/StatusCard";
import type { Dataset, DatasetPreview } from "../types";

export function DatasetPreviewPage() {
  const { datasetId } = useParams();
  const navigate = useNavigate();
  const id = Number(datasetId);
  const { user } = useAuth();
  const [dataset, setDataset] = useState<Dataset | null>(null);
  const [preview, setPreview] = useState<DatasetPreview | null>(null);
  const [validation, setValidation] = useState<Record<string, unknown>>({});

  useEffect(() => {
    if (!id) return;
    fetchDataset(id).then(setDataset).catch(() => setDataset(null));
    fetchDatasetPreview(id).then(setPreview).catch(() => setPreview(null));
    fetchDatasetValidation(id).then((response) => setValidation(response.validation_summary)).catch(() => setValidation({}));
  }, [id]);

  const canEdit = user?.role === "admin" || user?.role === "analyst";

  async function handleVerify() {
    await verifyDataset(id);
    const updated = await fetchDataset(id);
    setDataset(updated);
  }

  async function handleReject() {
    await rejectDataset(id);
    const updated = await fetchDataset(id);
    setDataset(updated);
  }

  if (!dataset || !preview) {
    return <div className="page-shell">Loading dataset preview...</div>;
  }

  return (
    <div className="page-shell">
      <div className="page-hero">
        <div>
          <p className="eyebrow">Step 2</p>
          <h2>{dataset.title}</h2>
          <p className="muted">
            Uploaded file: {dataset.original_filename}. Period: {dataset.period_start ?? "n/a"} - {dataset.period_end ?? "n/a"}.
          </p>
        </div>
        <div className="action-row">
          <button className="secondary-button" type="button" onClick={handleReject} disabled={!canEdit}>
            Reject
          </button>
          <button className="primary-button" type="button" onClick={handleVerify} disabled={!canEdit}>
            Verify dataset
          </button>
          <button
            className="primary-button"
            type="button"
            onClick={() => navigate(`/analysis/setup/${dataset.id}`)}
            disabled={!canEdit || (dataset.status !== "verified" && dataset.status !== "analyzed")}
          >
            Configure analysis
          </button>
        </div>
      </div>

      <ProcessStepper activeStep={1} />

      <div className="status-grid">
        <StatusCard title="Status" value={dataset.status} />
        <StatusCard title="Rows" value={dataset.row_count} accent="green" />
        <StatusCard title="Columns" value={preview.schema.fields.length} accent="orange" />
      </div>

      <div className="two-column">
        <section className="panel">
          <h3>Validation summary</h3>
          <pre className="json-box">{JSON.stringify(validation, null, 2)}</pre>
        </section>
        <section className="panel">
          <h3>Detected schema</h3>
          <div className="list-grid">
            {preview.schema.fields.map((field) => (
              <div key={field.name} className="list-item">
                <strong>{field.name}</strong>
                <span>{field.dtype}</span>
              </div>
            ))}
          </div>
        </section>
      </div>

      <section className="panel">
        <h3>Preview first 20 rows</h3>
        <DataPreviewTable rows={preview.preview} />
      </section>
    </div>
  );
}

import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { fetchDatasets } from "../api/datasets";
import { fetchReports } from "../api/reports";
import { ProcessStepper } from "../components/ProcessStepper";
import { StatusCard } from "../components/StatusCard";
import { PowerBIEmbedStub } from "../widgets/PowerBIEmbedStub";
import type { Dataset, Report } from "../types";

export function DashboardPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [reports, setReports] = useState<Report[]>([]);

  useEffect(() => {
    fetchDatasets().then(setDatasets).catch(() => setDatasets([]));
    fetchReports().then(setReports).catch(() => setReports([]));
  }, []);

  const verified = datasets.filter((dataset) => dataset.status === "verified").length;

  return (
    <div className="page-shell">
      <div className="page-hero">
        <div>
          <p className="eyebrow">Dashboard</p>
          <h2>Operational overview for the MVP workflow</h2>
          <p className="muted">
            The system supports manual file import now and leaves clean extension points for 1C HTTP/OData and Power BI Embedded.
          </p>
        </div>
        <Link to="/datasets/upload" className="primary-button">
          Upload dataset
        </Link>
      </div>

      <ProcessStepper activeStep={1} />

      <div className="status-grid">
        <StatusCard title="Datasets" value={datasets.length} />
        <StatusCard title="Verified datasets" value={verified} accent="green" />
        <StatusCard title="Reports" value={reports.length} accent="orange" />
      </div>

      <div className="two-column">
        <section className="panel">
          <h3>Recent datasets</h3>
          <div className="list-grid">
            {datasets.slice(0, 5).map((dataset) => (
              <Link key={dataset.id} to={`/datasets/${dataset.id}`} className="list-item">
                <strong>{dataset.title}</strong>
                <span>{dataset.status}</span>
              </Link>
            ))}
            {!datasets.length ? <p className="muted">No datasets yet.</p> : null}
          </div>
        </section>

        <section className="panel">
          <h3>Latest reports</h3>
          <div className="list-grid">
            {reports.slice(0, 5).map((report) => (
              <Link key={report.id} to={`/reports/${report.id}/edit`} className="list-item">
                <strong>{report.title}</strong>
                <span>v{report.version}</span>
              </Link>
            ))}
            {!reports.length ? <p className="muted">No reports yet.</p> : null}
          </div>
        </section>
      </div>

      <PowerBIEmbedStub filters={{ mode: "future-analytics" }} />
    </div>
  );
}

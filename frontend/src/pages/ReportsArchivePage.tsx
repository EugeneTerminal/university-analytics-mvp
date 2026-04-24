import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { fetchReports } from "../api/reports";
import type { Report } from "../types";

export function ReportsArchivePage() {
  const [reports, setReports] = useState<Report[]>([]);

  useEffect(() => {
    fetchReports().then(setReports).catch(() => setReports([]));
  }, []);

  return (
    <div className="page-shell">
      <div className="page-hero">
        <div>
          <p className="eyebrow">Reports</p>
          <h2>Report archive</h2>
          <p className="muted">Drafts and approved versions are preserved as separate report entities.</p>
        </div>
      </div>

      <section className="panel">
        <div className="list-grid">
          {reports.map((report) => (
            <Link className="list-item" key={report.id} to={`/reports/${report.id}/edit`}>
              <strong>{report.title}</strong>
              <span>
                v{report.version} • {report.status}
              </span>
            </Link>
          ))}
          {!reports.length ? <p className="muted">No reports available yet.</p> : null}
        </div>
      </section>
    </div>
  );
}

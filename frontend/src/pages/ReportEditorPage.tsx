import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { approveReport, createNewReportVersion, fetchReport, updateReport } from "../api/reports";
import { useAuth } from "../components/AuthProvider";
import { ProcessStepper } from "../components/ProcessStepper";
import type { Report } from "../types";

export function ReportEditorPage() {
  const { reportId } = useParams();
  const id = Number(reportId);
  const { user } = useAuth();
  const [report, setReport] = useState<Report | null>(null);
  const [title, setTitle] = useState("");
  const [summary, setSummary] = useState("");
  const [recommendations, setRecommendations] = useState("");

  const canEdit = user?.role === "admin" || user?.role === "analyst";
  const canApprove = user?.role === "admin";

  useEffect(() => {
    if (!id) return;
    fetchReport(id)
      .then((data) => {
        setReport(data);
        setTitle(data.title);
        setSummary(String(data.content_json.summary ?? ""));
        setRecommendations(
          Array.isArray(data.content_json.recommendations) ? data.content_json.recommendations.join("\n") : ""
        );
      })
      .catch(() => setReport(null));
  }, [id]);

  async function handleSave() {
    const updated = await updateReport(id, {
      title,
      content_json: {
        ...report?.content_json,
        summary,
        recommendations: recommendations.split("\n").filter(Boolean)
      }
    });
    setReport(updated);
  }

  async function handleApprove() {
    const updated = await approveReport(id);
    setReport(updated);
  }

  async function handleNewVersion() {
    const newVersion = await createNewReportVersion(id);
    setReport(newVersion);
    setTitle(newVersion.title);
    setSummary(String(newVersion.content_json.summary ?? ""));
    setRecommendations(
      Array.isArray(newVersion.content_json.recommendations) ? newVersion.content_json.recommendations.join("\n") : ""
    );
  }

  if (!report) {
    return <div className="page-shell">Loading report...</div>;
  }

  return (
    <div className="page-shell">
      <div className="page-hero">
        <div>
          <p className="eyebrow">Step 6</p>
          <h2>Report editor</h2>
          <p className="muted">
            Current version: {report.version}. Status: {report.status}.
          </p>
        </div>
        <div className="action-row">
          <button className="secondary-button" type="button" onClick={handleNewVersion} disabled={!canEdit}>
            New version
          </button>
          <button className="secondary-button" type="button" onClick={handleApprove} disabled={!canApprove}>
            Approve
          </button>
          <button className="primary-button" type="button" onClick={handleSave} disabled={!canEdit}>
            Save draft
          </button>
        </div>
      </div>

      <ProcessStepper activeStep={5} />

      <section className="panel form-panel">
        <label>
          Report title
          <input value={title} onChange={(event) => setTitle(event.target.value)} disabled={!canEdit} />
        </label>
        <label>
          Executive summary
          <textarea value={summary} onChange={(event) => setSummary(event.target.value)} rows={7} disabled={!canEdit} />
        </label>
        <label>
          Recommendations
          <textarea
            value={recommendations}
            onChange={(event) => setRecommendations(event.target.value)}
            rows={6}
            placeholder="One recommendation per line"
            disabled={!canEdit}
          />
        </label>
      </section>

      <section className="panel">
        <h3>Stored report payload</h3>
        <pre className="json-box">{JSON.stringify(report.content_json, null, 2)}</pre>
      </section>
    </div>
  );
}

import { PowerBIEmbedStub } from "../widgets/PowerBIEmbedStub";

export function AdminPage() {
  return (
    <div className="page-shell">
      <div className="page-hero">
        <div>
          <p className="eyebrow">Admin</p>
          <h2>System administration snapshot</h2>
          <p className="muted">This page is intentionally minimal in the MVP and focuses on integration boundaries and seeded access.</p>
        </div>
      </div>

      <div className="two-column">
        <section className="panel">
          <h3>Role matrix</h3>
          <div className="list-grid">
            <div className="list-item">
              <strong>admin</strong>
              <span>Full access to upload, analytics, reports and administration.</span>
            </div>
            <div className="list-item">
              <strong>analyst</strong>
              <span>Upload datasets, run analytics, generate explanations and prepare reports.</span>
            </div>
            <div className="list-item">
              <strong>manager</strong>
              <span>Read-only access to dashboards and reports.</span>
            </div>
          </div>
        </section>

        <section className="panel">
          <h3>Integration notes</h3>
          <div className="list-grid">
            <div className="list-item">
              <strong>1C integration</strong>
              <span>Planned extension through HTTP services and OData endpoints.</span>
            </div>
            <div className="list-item">
              <strong>LLM integration</strong>
              <span>Current AI service is mock-based and receives only aggregated summaries.</span>
            </div>
          </div>
        </section>
      </div>

      <PowerBIEmbedStub />
    </div>
  );
}

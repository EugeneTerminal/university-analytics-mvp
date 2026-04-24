interface PowerBIEmbedStubProps {
  reportId?: string;
  embedUrl?: string;
  accessToken?: string;
  filters?: Record<string, unknown>;
}

export function PowerBIEmbedStub({ reportId, embedUrl, accessToken, filters }: PowerBIEmbedStubProps) {
  return (
    <section className="panel powerbi-stub">
      <div>
        <p className="eyebrow">Power BI Embedded</p>
        <h3>Power BI Embedded will be connected on the next phase</h3>
        <p className="muted">
          The component already accepts future integration props and can be replaced with the `powerbi-client`
          implementation without changing parent pages.
        </p>
      </div>
      <dl className="stub-grid">
        <div>
          <dt>reportId</dt>
          <dd>{reportId ?? "mock-report-id"}</dd>
        </div>
        <div>
          <dt>embedUrl</dt>
          <dd>{embedUrl ?? "https://app.powerbi.com/reportEmbed"}</dd>
        </div>
        <div>
          <dt>accessToken</dt>
          <dd>{accessToken ? "provided" : "mock-access-token"}</dd>
        </div>
        <div>
          <dt>filters</dt>
          <dd>{filters ? JSON.stringify(filters) : "[]"}</dd>
        </div>
      </dl>
    </section>
  );
}

export function StatusCard({
  title,
  value,
  accent = "blue"
}: {
  title: string;
  value: string | number;
  accent?: "blue" | "green" | "orange";
}) {
  return (
    <div className={`status-card ${accent}`}>
      <span>{title}</span>
      <strong>{value}</strong>
    </div>
  );
}

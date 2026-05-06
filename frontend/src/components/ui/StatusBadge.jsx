import { formatStatusLabel } from "../../utils/formatters";

function StatusBadge({ status }) {
  const normalizedStatus = status?.toLowerCase();

  return (
    <span className={["ui-status", `ui-status-${normalizedStatus}`].filter(Boolean).join(" ")}>
      {formatStatusLabel(status)}
    </span>
  );
}

export default StatusBadge;
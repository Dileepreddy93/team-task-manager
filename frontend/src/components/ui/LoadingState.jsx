function LoadingState({
  label = "Loading...",
  description = "",
  variant = "page",
}) {
  return (
    <div
      className={["loading-state", `loading-state-${variant}`].filter(Boolean).join(" ")}
      role="status"
      aria-live="polite"
    >
      <span className="loading-spinner" aria-hidden="true" />
      <span className="loading-label">{label}</span>
      {description ? <span className="loading-description">{description}</span> : null}
    </div>
  );
}

export default LoadingState;
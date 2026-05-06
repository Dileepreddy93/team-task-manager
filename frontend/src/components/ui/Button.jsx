function Button({
  type = "button",
  variant = "primary",
  size = "md",
  fullWidth = false,
  loading = false,
  loadingLabel,
  disabled = false,
  className = "",
  children,
  ...props
}) {
  const classes = [
    "ui-button",
    `ui-button-${variant}`,
    size !== "md" ? `ui-button-${size}` : "",
    fullWidth ? "ui-button-block" : "",
    className,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <button
      type={type}
      className={classes}
      disabled={loading || disabled}
      aria-busy={loading}
      {...props}
    >
      {loading ? <span className="ui-button-spinner" aria-hidden="true" /> : null}
      <span>{loading ? loadingLabel ?? children : children}</span>
    </button>
  );
}

export default Button;
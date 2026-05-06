function Notice({ variant = "info", title, description, action, className = "" }) {
  const classes = ["ui-notice", `ui-notice-${variant}`, className].filter(Boolean).join(" ");

  return (
    <div className={classes} role={variant === "error" ? "alert" : "status"}>
      <div className="ui-notice-copy">
        {title ? <p className="ui-notice-title">{title}</p> : null}
        {description ? <p className="ui-notice-description">{description}</p> : null}
      </div>
      {action ? <div className="ui-notice-action">{action}</div> : null}
    </div>
  );
}

export default Notice;
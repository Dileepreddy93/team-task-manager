function Input({
  label,
  error,
  hint,
  as = "input",
  className = "",
  inputClassName = "",
  children,
  ...props
}) {
  const id = props.id ?? props.name;
  const inputClasses = ["ui-input", error ? "ui-input-error" : "", inputClassName]
    .filter(Boolean)
    .join(" ");

  let control = null;

  if (as === "textarea") {
    control = <textarea id={id} className={inputClasses} {...props} />;
  } else if (as === "select") {
    control = (
      <select id={id} className={inputClasses} {...props}>
        {children}
      </select>
    );
  } else {
    control = <input id={id} className={inputClasses} {...props} />;
  }

  return (
    <label className={["ui-field", className].filter(Boolean).join(" ")}>
      <span className="ui-field-label">{label}</span>
      {control}
      {error ? <span className="ui-field-error">{error}</span> : null}
      {!error && hint ? <span className="ui-field-hint">{hint}</span> : null}
    </label>
  );
}

export default Input;
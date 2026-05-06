function Card({
  as: Component = "section",
  title,
  description,
  actions,
  className = "",
  children,
}) {
  return (
    <Component className={["ui-card", className].filter(Boolean).join(" ")}>
      {title || description || actions ? (
        <div className="ui-card-header">
          <div className="ui-card-copy">
            {title ? <h3 className="ui-card-title">{title}</h3> : null}
            {description ? <p className="ui-card-description">{description}</p> : null}
          </div>
          {actions ? <div className="ui-card-actions">{actions}</div> : null}
        </div>
      ) : null}
      {children}
    </Component>
  );
}

export default Card;
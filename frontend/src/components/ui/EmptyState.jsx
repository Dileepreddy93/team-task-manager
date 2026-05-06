function EmptyState({ title, description, action }) {
  return (
    <div className="empty-state">
      <h3 className="empty-state-title">{title}</h3>
      <p className="empty-state-description">{description}</p>
      {action ? <div className="empty-state-actions">{action}</div> : null}
    </div>
  );
}

export default EmptyState;
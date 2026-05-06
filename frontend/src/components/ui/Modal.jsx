import { useId } from "react";

function Modal({ open, title, description, onClose, children, footer }) {
  const titleId = useId();

  if (!open) {
    return null;
  }

  return (
    <div className="ui-modal-backdrop" role="presentation" onClick={onClose}>
      <div
        className="ui-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        onClick={(event) => event.stopPropagation()}
      >
        <div className="ui-modal-header">
          <div className="ui-modal-copy">
            <h2 id={titleId} className="ui-modal-title">
              {title}
            </h2>
            {description ? <p className="ui-modal-description">{description}</p> : null}
          </div>
          <button
            type="button"
            className="ui-modal-close"
            aria-label="Close dialog"
            onClick={onClose}
          >
            ×
          </button>
        </div>
        <div className="ui-modal-body">{children}</div>
        {footer ? <div className="ui-modal-footer">{footer}</div> : null}
      </div>
    </div>
  );
}

export default Modal;
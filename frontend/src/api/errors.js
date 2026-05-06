function formatFieldLabel(fieldName) {
  const label = fieldName.replaceAll("_", " ");
  return label.charAt(0).toUpperCase() + label.slice(1);
}

function getFirstErrorValue(value) {
  if (Array.isArray(value) && value.length > 0) {
    return value[0];
  }

  if (typeof value === "string") {
    return value;
  }

  return "";
}

export function getApiFieldErrors(error) {
  const payload = error?.response?.data;

  if (!payload || typeof payload === "string") {
    return {};
  }

  const fieldErrors = {};

  for (const [fieldName, value] of Object.entries(payload)) {
    if (fieldName === "detail" || fieldName === "non_field_errors") {
      continue;
    }

    const message = getFirstErrorValue(value);
    if (message) {
      fieldErrors[fieldName] = message;
    }
  }

  return fieldErrors;
}

export function getApiGeneralErrorMessage(error, fallbackMessage = "") {
  const payload = error?.response?.data;

  if (!payload) {
    return fallbackMessage;
  }

  if (typeof payload === "string") {
    return payload;
  }

  if (payload.detail) {
    return payload.detail;
  }

  if (Array.isArray(payload.non_field_errors) && payload.non_field_errors.length > 0) {
    return payload.non_field_errors[0];
  }

  return fallbackMessage;
}

export function getApiErrorMessage(error, fallbackMessage) {
  const generalError = getApiGeneralErrorMessage(error, "");
  if (generalError) {
    return generalError;
  }

  const fieldErrors = getApiFieldErrors(error);
  const firstFieldEntry = Object.entries(fieldErrors)[0];

  if (firstFieldEntry) {
    const [fieldName, value] = firstFieldEntry;
    return `${formatFieldLabel(fieldName)}: ${value}`;
  }

  return fallbackMessage;
}

import axios from "axios";

const USER_STORAGE_KEY = "team-task-manager.user";

function resolveApiBaseUrl() {
  const configuredBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim();

  if (configuredBaseUrl) {
    return configuredBaseUrl.replace(/\/+$/, "");
  }

  if (import.meta.env.DEV) {
    return "http://127.0.0.1:8000/api";
  }

  throw new Error("VITE_API_BASE_URL must be set for production builds.");
}

const API_BASE_URL = resolveApiBaseUrl();

let accessToken = null;
let cachedUser = null;
let refreshRequest = null;
let authFailureHandler = null;

function getStorage() {
  if (typeof window === "undefined") {
    return null;
  }

  return window.sessionStorage;
}

function parseStoredUser() {
  const storage = getStorage();
  if (!storage) {
    return null;
  }

  const rawValue = storage.getItem(USER_STORAGE_KEY);
  if (!rawValue) {
    return null;
  }

  try {
    return JSON.parse(rawValue);
  } catch {
    storage.removeItem(USER_STORAGE_KEY);
    return null;
  }
}

cachedUser = parseStoredUser();

export const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (
      error.response?.status !== 401 ||
      !originalRequest ||
      originalRequest._retry ||
      originalRequest.skipAuthRefresh
    ) {
      throw error;
    }

    originalRequest._retry = true;

    try {
      await refreshAccessToken({ suppressAuthFailure: true });
      originalRequest.headers = originalRequest.headers ?? {};
      if (accessToken) {
        originalRequest.headers.Authorization = `Bearer ${accessToken}`;
      }
      return api(originalRequest);
    } catch {
      clearStoredSession();
      authFailureHandler?.();
      throw error;
    }
  }
);

export function setAccessToken(token) {
  accessToken = token;
}

export function readStoredUser() {
  cachedUser = parseStoredUser();
  return cachedUser;
}

export function writeStoredUser(user) {
  cachedUser = user;
  const storage = getStorage();
  storage?.setItem(USER_STORAGE_KEY, JSON.stringify(user));
}

export function clearStoredSession() {
  accessToken = null;
  cachedUser = null;
  const storage = getStorage();
  storage?.removeItem(USER_STORAGE_KEY);
}

export function registerAuthFailureHandler(handler) {
  authFailureHandler = handler;
}

export async function refreshAccessToken(options = {}) {
  if (refreshRequest) {
    return refreshRequest;
  }

  refreshRequest = api
    .post("/token/refresh/", null, { skipAuthRefresh: true })
    .then((response) => {
      setAccessToken(response.data.access);
      return response.data.access;
    })
    .catch((error) => {
      setAccessToken(null);
      if (!options.suppressAuthFailure) {
        authFailureHandler?.();
      }
      throw error;
    })
    .finally(() => {
      refreshRequest = null;
    });

  return refreshRequest;
}

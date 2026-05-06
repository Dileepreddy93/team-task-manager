import { api } from "./client";

function unwrap(request) {
  return request.then((response) => response.data);
}

export function signupUser(payload) {
  return unwrap(api.post("/signup/", payload, { skipAuthRefresh: true }));
}

export function loginUser(payload) {
  return unwrap(api.post("/login/", payload, { skipAuthRefresh: true }));
}

export function logoutUser() {
  return unwrap(api.post("/logout/", null, { skipAuthRefresh: true }));
}

export function fetchProfile() {
  return unwrap(api.get("/profile/"));
}

export function fetchUsers() {
  return unwrap(api.get("/users/"));
}

export function fetchProjects() {
  return unwrap(api.get("/projects/"));
}

export function createProject(payload) {
  return unwrap(api.post("/projects/", payload));
}

export function updateProject(projectId, payload) {
  return unwrap(api.patch(`/projects/${projectId}/`, payload));
}

export function deleteProject(projectId) {
  return unwrap(api.delete(`/projects/${projectId}/`));
}

export function fetchTasks(params = {}) {
  return unwrap(api.get("/tasks/", { params }));
}

export function createTask(payload) {
  return unwrap(api.post("/tasks/", payload));
}

export function updateTask(taskId, payload) {
  return unwrap(api.patch(`/tasks/${taskId}/`, payload));
}

export function fetchDashboard() {
  return unwrap(api.get("/dashboard/"));
}

import axios from "axios";

const api = axios.create({ baseURL: "/api" });

export const getTasks = (params = {}) => api.get("/tasks", { params }).then(r => r.data);
export const getUsers = () => api.get("/users").then(r => r.data);
export const getProjects = () => api.get("/projects").then(r => r.data);
export const getStats = () => api.get("/stats").then(r => r.data);
export const getOverdue = () => api.get("/tasks/overdue").then(r => r.data);
export const getActivity = (limit = 30) => api.get("/activity", { params: { limit } }).then(r => r.data);
export const getTaskActivity = (taskId) => api.get(`/tasks/${taskId}/activity`).then(r => r.data);
export const createTask = (payload) => api.post("/tasks", payload).then(r => r.data);
export const updateTask = (id, payload) => api.patch(`/tasks/${id}`, payload).then(r => r.data);
export const deleteTask = (id) => api.delete(`/tasks/${id}`).then(r => r.data);

export default api;

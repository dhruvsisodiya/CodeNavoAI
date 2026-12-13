import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8001/api",
  timeout: 300000,
});

export const indexRepository = (url) =>
  api.post("/index", { url }).then((res) => res.data);

export const getRepository = () =>
  api.get("/repository").then((res) => res.data);

export const askQuestion = (question) =>
  api.post("/ask", { question, top_k: 5 }).then((res) => res.data);

export const searchCode = (question) =>
  api.post("/search", { question, top_k: 10 }).then((res) => res.data);

export const analyzeRepository = () =>
  api.get("/analysis").then((res) => res.data);

export const suggestFixes = () =>
  api.post("/fixes", { max_issues: 5 }).then((res) => res.data);

export const getArchitecture = () =>
  api.get("/architecture").then((res) => res.data);

export const generateTests = (question) =>
  api.post("/tests", { question, top_k: 5 }).then((res) => res.data);

export const runAgent = (question) =>
  api.post("/agent", { question, top_k: 5 }).then((res) => res.data);

export const getTools = () =>
  api.get("/tools").then((res) => res.data);

export default api;
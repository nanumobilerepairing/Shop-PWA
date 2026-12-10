import axios from "axios";
import { supabase } from "../lib/supabaseClient";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 25_000,
  headers: {
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.request.use(async (config) => {
  const method = (config.method || "get").toLowerCase();
  if (typeof navigator !== "undefined" && !navigator.onLine && method !== "get") {
    return Promise.reject(new Error("You are offline. Reconnect to save changes."));
  }

  if (supabase) {
    const { data } = await supabase.auth.getSession();
    const token = data?.session?.access_token;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && supabase && originalRequest && !originalRequest._retry) {
      originalRequest._retry = true;
      const { data, error: refreshError } = await supabase.auth.refreshSession();
      if (!refreshError && data?.session?.access_token) {
        originalRequest.headers.Authorization = `Bearer ${data.session.access_token}`;
        return apiClient(originalRequest);
      }
      window.dispatchEvent(new CustomEvent("nanu:session-expired"));
    }
    return Promise.reject(error);
  }
);

export function extractErrorMessage(error, fallback = "Something went wrong. Please try again.") {
  if (!error) return fallback;
  if (typeof navigator !== "undefined" && !navigator.onLine) {
    return "You appear to be offline. Please check your internet connection.";
  }
  const serverMessage = error.response?.data?.error?.message || error.response?.data?.detail;
  if (typeof serverMessage === "string" && serverMessage.trim()) {
    return serverMessage;
  }
  if (error.code === "ECONNABORTED") {
    return "Server is waking up or taking too long to respond. Please retry in a moment.";
  }
  if (error.message && !error.message.includes("status code")) {
    return error.message;
  }
  return fallback;
}

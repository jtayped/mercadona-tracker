import axios from "axios";
import { env } from "~/env.js";

const isServer = typeof window === "undefined";

const getBaseUrl = () => {
  // If we're making the request from a Next.js Server Component or API Route
  if (isServer) {
    if (env.BACKEND_INTERNAL_URL) {
      return env.BACKEND_INTERNAL_URL;
    }
    return env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api";
  }

  // If we're making the request from the browser in production, 
  // Nginx will proxy the relative `/api` route to the backend
  if (env.NODE_ENV === "production") {
    return "/api";
  }

  // If we're making the request from the browser in development
  return env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api";
};

export const api = axios.create({
  baseURL: getBaseUrl(),
});

export default api;

import createClient from "openapi-fetch";
import type { paths } from "./api-types";

// Create a typed fetch client that will use the generated OpenAPI types.
// VITE_API_URL handles environment separation between dev, test, and production.
export const api = createClient<paths>({
  baseUrl: import.meta.env.VITE_API_URL,
  // Ensure cookies are sent with every request
  credentials: "include",
});

// Suppress unhandled 401/403 noise in the console.
// These are expected during unauthenticated page loads (e.g. /api/v1/users/me probe).
// The individual call sites handle the error response — no throw needed.
api.use({
  async onResponse({ response }) {
    if (response.status === 401 || response.status === 403) {
      // Return the response as-is so callers can inspect `error`
      return response;
    }
  },
});

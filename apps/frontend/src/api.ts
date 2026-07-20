import createClient from "openapi-fetch";
import type { paths } from "./api-types";

// Create a typed fetch client that will use the generated OpenAPI types.
// VITE_API_URL handles environment separation between dev, test, and production.
export const api = createClient<paths>({
  baseUrl: import.meta.env.VITE_API_URL,
  // Ensure cookies are sent with every request
  credentials: "include",
});

import { api } from "@/api";

export async function getPlans() {
  const { data, error } = await api.GET("/api/v1/billing/plans");
  if (error) throw new Error("Failed to fetch plans");
  return data.data;
}

export async function getSubscription() {
  const { data, error } = await api.GET("/api/v1/billing/subscription");
  if (error) throw new Error("Failed to fetch subscription");
  return data.data;
}

export async function getEntitlements() {
  const { data, error } = await api.GET("/api/v1/billing/entitlements");
  if (error) throw new Error("Failed to fetch entitlements");
  return data.data;
}

export async function getMyUpgradeRequest() {
  const { data, error } = await api.GET("/api/v1/billing/upgrade-request");
  if (error) throw new Error("Failed to fetch upgrade request");
  return data.data;
}

export async function submitUpgradeRequest(requestedPlanId: string, userNote?: string) {
  const { data, error } = await api.POST("/api/v1/billing/upgrade-request", {
    body: { requested_plan_id: requestedPlanId, user_note: userNote },
  });
  if (error) throw new Error("Failed to submit upgrade request");
  return data.data;
}

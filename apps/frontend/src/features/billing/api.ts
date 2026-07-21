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

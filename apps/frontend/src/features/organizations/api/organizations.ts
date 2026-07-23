import { api } from "@/api";

export type OrgMemberRole = "owner" | "admin" | "member";

export interface OrganizationRead {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  logo_url: string | null;
  owner_id: string;
  created_at: string;
  updated_at: string;
}

export interface OrganizationWithRole extends OrganizationRead {
  current_user_role: OrgMemberRole;
}

export interface MemberRead {
  id: string;
  org_id: string;
  user_id: string;
  role: OrgMemberRole;
  created_at: string;
}

export interface InviteRead {
  id: string;
  org_id: string;
  email: string;
  role: OrgMemberRole;
  status: "pending" | "accepted" | "declined" | "expired";
  created_at: string;
}

export interface OrganizationCreate {
  name: string;
  description?: string;
  logo_url?: string;
}

export interface OrganizationUpdate {
  name?: string;
  description?: string;
  logo_url?: string;
}

export interface InviteCreate {
  email: string;
  role?: OrgMemberRole;
}

// ---------------------------------------------------------------------------
// API functions
// ---------------------------------------------------------------------------

export async function fetchMyOrganizations(): Promise<OrganizationWithRole[]> {
  const res = await api.GET("/api/v1/organizations" as any, {});
  if (res.error) throw new Error("Failed to fetch organizations");
  return (res.data as any)?.data ?? [];
}

export async function fetchOrganization(orgId: string): Promise<OrganizationRead> {
  const res = await api.GET("/api/v1/organizations/{org_id}" as any, {
    params: { path: { org_id: orgId } },
  });
  if (res.error) throw new Error("Failed to fetch organization");
  return (res.data as any)?.data;
}

export async function createOrganization(body: OrganizationCreate): Promise<OrganizationRead> {
  const res = await api.POST("/api/v1/organizations" as any, { body });
  if (res.error) throw new Error("Failed to create organization");
  return (res.data as any)?.data;
}

export async function updateOrganization(orgId: string, body: OrganizationUpdate): Promise<OrganizationRead> {
  const res = await api.PATCH("/api/v1/organizations/{org_id}" as any, {
    params: { path: { org_id: orgId } },
    body,
  });
  if (res.error) throw new Error("Failed to update organization");
  return (res.data as any)?.data;
}

export async function deleteOrganization(orgId: string): Promise<void> {
  await api.DELETE("/api/v1/organizations/{org_id}" as any, {
    params: { path: { org_id: orgId } },
  });
}

export async function fetchMembers(orgId: string): Promise<MemberRead[]> {
  const res = await api.GET("/api/v1/organizations/{org_id}/members" as any, {
    params: { path: { org_id: orgId } },
  });
  if (res.error) throw new Error("Failed to fetch members");
  return (res.data as any)?.data ?? [];
}

export async function removeMember(orgId: string, userId: string): Promise<void> {
  await api.DELETE("/api/v1/organizations/{org_id}/members/{user_id}" as any, {
    params: { path: { org_id: orgId, user_id: userId } },
  });
}

export async function updateMemberRole(orgId: string, userId: string, role: OrgMemberRole): Promise<MemberRead> {
  const res = await api.PATCH("/api/v1/organizations/{org_id}/members/{user_id}/role" as any, {
    params: { path: { org_id: orgId, user_id: userId } },
    body: { role },
  });
  if (res.error) throw new Error("Failed to update member role");
  return (res.data as any)?.data;
}

export async function inviteMember(orgId: string, body: InviteCreate): Promise<InviteRead> {
  const res = await api.POST("/api/v1/organizations/{org_id}/members/invite" as any, {
    params: { path: { org_id: orgId } },
    body,
  });
  if (res.error) throw new Error("Failed to send invitation");
  return (res.data as any)?.data;
}

export async function fetchInvites(orgId: string): Promise<InviteRead[]> {
  const res = await api.GET("/api/v1/organizations/{org_id}/invites" as any, {
    params: { path: { org_id: orgId } },
  });
  if (res.error) throw new Error("Failed to fetch invites");
  return (res.data as any)?.data ?? [];
}

export async function acceptInvite(token: string): Promise<MemberRead> {
  const res = await api.POST("/api/v1/organizations/invites/{token}/accept" as any, {
    params: { path: { token } },
  });
  if (res.error) throw new Error("Failed to accept invitation");
  return (res.data as any)?.data;
}

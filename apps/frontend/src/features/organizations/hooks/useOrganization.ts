import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  fetchMyOrganizations,
  fetchOrganization,
  createOrganization,
  updateOrganization,
  deleteOrganization,
  fetchMembers,
  removeMember,
  updateMemberRole,
  inviteMember,
  fetchInvites,
  acceptInvite,
  type OrganizationCreate,
  type OrganizationUpdate,
  type InviteCreate,
  type OrgMemberRole,
} from "../api/organizations";

// Query keys
export const orgKeys = {
  all: ["organizations"] as const,
  lists: () => [...orgKeys.all, "list"] as const,
  detail: (id: string) => [...orgKeys.all, "detail", id] as const,
  members: (id: string) => [...orgKeys.all, id, "members"] as const,
  invites: (id: string) => [...orgKeys.all, id, "invites"] as const,
};

// ---------------------------------------------------------------------------
// Queries
// ---------------------------------------------------------------------------

export function useMyOrganizations() {
  return useQuery({
    queryKey: orgKeys.lists(),
    queryFn: fetchMyOrganizations,
  });
}

export function useOrganization(orgId: string) {
  return useQuery({
    queryKey: orgKeys.detail(orgId),
    queryFn: () => fetchOrganization(orgId),
    enabled: !!orgId,
  });
}

export function useOrganizationMembers(orgId: string) {
  return useQuery({
    queryKey: orgKeys.members(orgId),
    queryFn: () => fetchMembers(orgId),
    enabled: !!orgId,
  });
}

export function useOrganizationInvites(orgId: string) {
  return useQuery({
    queryKey: orgKeys.invites(orgId),
    queryFn: () => fetchInvites(orgId),
    enabled: !!orgId,
  });
}

// ---------------------------------------------------------------------------
// Mutations
// ---------------------------------------------------------------------------

export function useCreateOrganization() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: OrganizationCreate) => createOrganization(data),
    onSuccess: () => qc.invalidateQueries({ queryKey: orgKeys.lists() }),
  });
}

export function useUpdateOrganization(orgId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: OrganizationUpdate) => updateOrganization(orgId, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: orgKeys.detail(orgId) });
      qc.invalidateQueries({ queryKey: orgKeys.lists() });
    },
  });
}

export function useDeleteOrganization() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (orgId: string) => deleteOrganization(orgId),
    onSuccess: () => qc.invalidateQueries({ queryKey: orgKeys.lists() }),
  });
}

export function useRemoveMember(orgId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (userId: string) => removeMember(orgId, userId),
    onSuccess: () => qc.invalidateQueries({ queryKey: orgKeys.members(orgId) }),
  });
}

export function useUpdateMemberRole(orgId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ userId, role }: { userId: string; role: OrgMemberRole }) =>
      updateMemberRole(orgId, userId, role),
    onSuccess: () => qc.invalidateQueries({ queryKey: orgKeys.members(orgId) }),
  });
}

export function useInviteMember(orgId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: InviteCreate) => inviteMember(orgId, data),
    onSuccess: () => qc.invalidateQueries({ queryKey: orgKeys.invites(orgId) }),
  });
}

export function useAcceptInvite() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (token: string) => acceptInvite(token),
    onSuccess: () => qc.invalidateQueries({ queryKey: orgKeys.lists() }),
  });
}

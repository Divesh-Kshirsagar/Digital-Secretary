import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  fetchOrgProjects,
  fetchProject,
  createProject,
  updateProject,
  archiveProject,
  restoreProject,
  deleteProject,
  fetchProjectPreferences,
  updateProjectPreferences,
  fetchSecretaryPreferences,
  updateSecretaryPreferences,
  fetchProjectMembers,
  type ProjectCreate,
  type ProjectUpdate,
  type ProjectPreferencesUpdate,
  type ProjectSecretaryPreferencesUpdate,
} from "../api/projects";

export const projectKeys = {
  all: ["projects"] as const,
  byOrg: (orgId: string) => [...projectKeys.all, "org", orgId] as const,
  detail: (id: string) => [...projectKeys.all, "detail", id] as const,
  preferences: (id: string) => [...projectKeys.all, id, "preferences"] as const,
  secretaryPrefs: (id: string) => [...projectKeys.all, id, "secretary-preferences"] as const,
  members: (id: string) => [...projectKeys.all, id, "members"] as const,
};

// ---------------------------------------------------------------------------
// Queries
// ---------------------------------------------------------------------------

export function useOrgProjects(orgId: string, includeArchived = false) {
  return useQuery({
    queryKey: [...projectKeys.byOrg(orgId), { includeArchived }],
    queryFn: () => fetchOrgProjects(orgId, includeArchived),
    enabled: !!orgId,
  });
}

export function useProject(projectId: string) {
  return useQuery({
    queryKey: projectKeys.detail(projectId),
    queryFn: () => fetchProject(projectId),
    enabled: !!projectId,
  });
}

export function useProjectPreferences(projectId: string) {
  return useQuery({
    queryKey: projectKeys.preferences(projectId),
    queryFn: () => fetchProjectPreferences(projectId),
    enabled: !!projectId,
  });
}

export function useSecretaryPreferences(projectId: string) {
  return useQuery({
    queryKey: projectKeys.secretaryPrefs(projectId),
    queryFn: () => fetchSecretaryPreferences(projectId),
    enabled: !!projectId,
  });
}

export function useProjectMembers(projectId: string) {
  return useQuery({
    queryKey: projectKeys.members(projectId),
    queryFn: () => fetchProjectMembers(projectId),
    enabled: !!projectId,
  });
}

// ---------------------------------------------------------------------------
// Mutations
// ---------------------------------------------------------------------------

export function useCreateProject(orgId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: ProjectCreate) => createProject(orgId, data),
    onSuccess: () => qc.invalidateQueries({ queryKey: projectKeys.byOrg(orgId) }),
  });
}

export function useUpdateProject(projectId: string, orgId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: ProjectUpdate) => updateProject(projectId, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: projectKeys.detail(projectId) });
      qc.invalidateQueries({ queryKey: projectKeys.byOrg(orgId) });
    },
  });
}

export function useArchiveProject(orgId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (projectId: string) => archiveProject(projectId),
    onSuccess: () => qc.invalidateQueries({ queryKey: projectKeys.byOrg(orgId) }),
  });
}

export function useRestoreProject(orgId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (projectId: string) => restoreProject(projectId),
    onSuccess: () => qc.invalidateQueries({ queryKey: projectKeys.byOrg(orgId) }),
  });
}

export function useDeleteProject(orgId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (projectId: string) => deleteProject(projectId),
    onSuccess: () => qc.invalidateQueries({ queryKey: projectKeys.byOrg(orgId) }),
  });
}

export function useUpdateProjectPreferences(projectId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: ProjectPreferencesUpdate) => updateProjectPreferences(projectId, data),
    onSuccess: () => qc.invalidateQueries({ queryKey: projectKeys.preferences(projectId) }),
  });
}

export function useUpdateSecretaryPreferences(projectId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: ProjectSecretaryPreferencesUpdate) => updateSecretaryPreferences(projectId, data),
    onSuccess: () => qc.invalidateQueries({ queryKey: projectKeys.secretaryPrefs(projectId) }),
  });
}

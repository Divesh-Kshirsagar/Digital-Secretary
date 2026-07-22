import { api } from "@/api";

export type ProjectStatus = "active" | "archived" | "deleted";
export type ProjectMemberRole = "owner" | "manager" | "contributor" | "viewer";
export type AIAutonomyLevel = "full" | "suggest" | "manual";

export interface ProjectRead {
  id: string;
  org_id: string;
  name: string;
  slug: string;
  description: string | null;
  status: ProjectStatus;
  created_by: string | null;
  created_at: string;
  updated_at: string;
}

export interface ProjectWithRole extends ProjectRead {
  current_user_role: ProjectMemberRole | null;
}

export interface ProjectCreate {
  name: string;
  description?: string;
}

export interface ProjectUpdate {
  name?: string;
  description?: string;
}

export interface ProjectPreferencesRead {
  id: string;
  project_id: string;
  default_view: string;
  default_layout: string;
  timezone: string;
  working_days: string;
  theme: string | null;
}

export interface ProjectPreferencesUpdate {
  default_view?: string;
  default_layout?: string;
  timezone?: string;
  working_days?: string;
  theme?: string;
}

export interface ProjectSecretaryPreferencesRead {
  id: string;
  project_id: string;
  ai_tone: string;
  ai_autonomy_level: AIAutonomyLevel;
  auto_capture: boolean;
}

export interface ProjectSecretaryPreferencesUpdate {
  ai_tone?: string;
  ai_autonomy_level?: AIAutonomyLevel;
  auto_capture?: boolean;
}

export interface ProjectMemberRead {
  id: string;
  project_id: string;
  user_id: string;
  role: ProjectMemberRole;
  created_at: string;
}

// ---------------------------------------------------------------------------
// API functions
// ---------------------------------------------------------------------------

export async function fetchOrgProjects(orgId: string, includeArchived = false): Promise<ProjectWithRole[]> {
  const res = await api.GET("/api/v1/organizations/{org_id}/projects" as any, {
    params: { path: { org_id: orgId }, query: { include_archived: includeArchived } },
  });
  if (res.error) throw new Error("Failed to fetch projects");
  return (res.data as any)?.data ?? [];
}

export async function fetchProject(projectId: string): Promise<ProjectWithRole> {
  const res = await api.GET("/api/v1/projects/{project_id}" as any, {
    params: { path: { project_id: projectId } },
  });
  if (res.error) throw new Error("Failed to fetch project");
  return (res.data as any)?.data;
}

export async function createProject(orgId: string, body: ProjectCreate): Promise<ProjectRead> {
  const res = await api.POST("/api/v1/organizations/{org_id}/projects" as any, {
    params: { path: { org_id: orgId } },
    body,
  });
  if (res.error) throw new Error("Failed to create project");
  return (res.data as any)?.data;
}

export async function updateProject(projectId: string, body: ProjectUpdate): Promise<ProjectRead> {
  const res = await api.PATCH("/api/v1/projects/{project_id}" as any, {
    params: { path: { project_id: projectId } },
    body,
  });
  if (res.error) throw new Error("Failed to update project");
  return (res.data as any)?.data;
}

export async function archiveProject(projectId: string): Promise<ProjectRead> {
  const res = await api.POST("/api/v1/projects/{project_id}/archive" as any, {
    params: { path: { project_id: projectId } },
  });
  if (res.error) throw new Error("Failed to archive project");
  return (res.data as any)?.data;
}

export async function restoreProject(projectId: string): Promise<ProjectRead> {
  const res = await api.POST("/api/v1/projects/{project_id}/restore" as any, {
    params: { path: { project_id: projectId } },
  });
  if (res.error) throw new Error("Failed to restore project");
  return (res.data as any)?.data;
}

export async function deleteProject(projectId: string): Promise<void> {
  await api.DELETE("/api/v1/projects/{project_id}" as any, {
    params: { path: { project_id: projectId } },
  });
}

export async function fetchProjectPreferences(projectId: string): Promise<ProjectPreferencesRead> {
  const res = await api.GET("/api/v1/projects/{project_id}/preferences" as any, {
    params: { path: { project_id: projectId } },
  });
  if (res.error) throw new Error("Failed to fetch preferences");
  return (res.data as any)?.data;
}

export async function updateProjectPreferences(projectId: string, body: ProjectPreferencesUpdate): Promise<ProjectPreferencesRead> {
  const res = await api.PATCH("/api/v1/projects/{project_id}/preferences" as any, {
    params: { path: { project_id: projectId } },
    body,
  });
  if (res.error) throw new Error("Failed to update preferences");
  return (res.data as any)?.data;
}

export async function fetchSecretaryPreferences(projectId: string): Promise<ProjectSecretaryPreferencesRead> {
  const res = await api.GET("/api/v1/projects/{project_id}/secretary-preferences" as any, {
    params: { path: { project_id: projectId } },
  });
  if (res.error) throw new Error("Failed to fetch secretary preferences");
  return (res.data as any)?.data;
}

export async function updateSecretaryPreferences(projectId: string, body: ProjectSecretaryPreferencesUpdate): Promise<ProjectSecretaryPreferencesRead> {
  const res = await api.PATCH("/api/v1/projects/{project_id}/secretary-preferences" as any, {
    params: { path: { project_id: projectId } },
    body,
  });
  if (res.error) throw new Error("Failed to update secretary preferences");
  return (res.data as any)?.data;
}

export async function fetchProjectMembers(projectId: string): Promise<ProjectMemberRead[]> {
  const res = await api.GET("/api/v1/projects/{project_id}/members" as any, {
    params: { path: { project_id: projectId } },
  });
  if (res.error) throw new Error("Failed to fetch members");
  return (res.data as any)?.data ?? [];
}

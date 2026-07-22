import { api } from "@/lib/api";
import { Context, ContextTreeItem, CreateContextPayload, UpdateContextPayload } from "./types";

export const getContexts = async (projectId: string, tree: boolean = true) => {
  const response = await api.get<{ data: ContextTreeItem[] | Context[] }>(
    `/api/v1/projects/${projectId}/contexts`,
    { params: { tree } }
  );
  return response.data.data;
};

export const createContext = async (projectId: string, data: CreateContextPayload) => {
  const response = await api.post<{ data: Context }>(`/api/v1/projects/${projectId}/contexts`, data);
  return response.data.data;
};

export const updateContext = async (projectId: string, contextId: string, data: UpdateContextPayload) => {
  const response = await api.patch<{ data: Context }>(`/api/v1/projects/${projectId}/contexts/${contextId}`, data);
  return response.data.data;
};

export const deleteContext = async (projectId: string, contextId: string) => {
  const response = await api.delete(`/api/v1/projects/${projectId}/contexts/${contextId}`);
  return response.data;
};

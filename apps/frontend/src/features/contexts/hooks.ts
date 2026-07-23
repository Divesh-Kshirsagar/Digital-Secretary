import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getContexts, createContext, updateContext, deleteContext } from "./api";
import type { CreateContextPayload, UpdateContextPayload } from "./types";

export const useContexts = (projectId: string) => {
  const queryClient = useQueryClient();

  const contextsQuery = useQuery({
    queryKey: ["projects", projectId, "contexts"],
    queryFn: () => getContexts(projectId, true),
    enabled: !!projectId,
  });

  const createMutation = useMutation({
    mutationFn: (data: CreateContextPayload) => createContext(projectId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects", projectId, "contexts"] });
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ contextId, data }: { contextId: string; data: UpdateContextPayload }) =>
      updateContext(projectId, contextId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects", projectId, "contexts"] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (contextId: string) => deleteContext(projectId, contextId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects", projectId, "contexts"] });
    },
  });

  return {
    contexts: contextsQuery.data || [],
    isLoading: contextsQuery.isLoading,
    isError: contextsQuery.isError,
    createContext: createMutation.mutateAsync,
    updateContext: updateMutation.mutateAsync,
    deleteContext: deleteMutation.mutateAsync,
    isCreating: createMutation.isPending,
    isUpdating: updateMutation.isPending,
    isDeleting: deleteMutation.isPending,
  };
};

import React from "react";
import { useParams, Navigate } from "react-router";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { ContextExplorer } from "@/features/contexts/components/ContextExplorer";

export function ProjectWorkspace() {
  const { projectId } = useParams<{ projectId: string }>();

  if (!projectId) {
    return <Navigate to="/projects" replace />;
  }

  // Fetch project details to show name (optional, but good for UX)
  const { data: project, isLoading } = useQuery({
    queryKey: ["projects", projectId],
    queryFn: async () => {
      const res = await api.get(`/api/v1/projects/${projectId}`);
      return res.data.data;
    },
  });

  return (
    <div className="flex flex-1 h-full overflow-hidden">
      {/* Context Sidebar on the left */}
      <ContextExplorer projectId={projectId} />

      {/* Main Workspace Area (Entities will go here in Phase 4) */}
      <div className="flex-1 bg-background flex flex-col min-w-0">
        <header className="h-14 flex items-center px-6 border-b border-border bg-card/50">
          {isLoading ? (
            <div className="h-4 w-32 bg-muted animate-pulse rounded" />
          ) : (
            <h2 className="font-semibold text-lg">{project?.name || "Project Workspace"}</h2>
          )}
        </header>
        
        <div className="flex-1 p-8 flex items-center justify-center">
          <div className="text-center space-y-2 max-w-md">
            <h3 className="text-xl font-medium">Workspace Ready</h3>
            <p className="text-muted-foreground">
              Select or create a Context from the sidebar. The Entity System (Tasks, Notes, Decisions) will be implemented here in Phase 4.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

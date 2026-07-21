import { useNavigate } from "react-router-dom";
import { Archive, MoreHorizontal, Folder, FolderOpen } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import type { ProjectWithRole } from "../api/projects";
import { useArchiveProject } from "../hooks/useProject";
import { useProjectStore } from "../store/projectStore";
import { useOrgStore } from "@/features/organizations/store/orgStore";

const STATUS_COLORS = {
  active: "bg-emerald-500/15 text-emerald-700 border-emerald-500/25",
  archived: "bg-amber-500/15 text-amber-700 border-amber-500/25",
  deleted: "bg-red-500/15 text-red-700 border-red-500/25",
};

interface ProjectCardProps {
  project: ProjectWithRole;
}

export function ProjectCard({ project }: ProjectCardProps) {
  const navigate = useNavigate();
  const activeOrgId = useOrgStore((s) => s.activeOrgId);
  const setActiveProjectId = useProjectStore((s) => s.setActiveProjectId);
  const archiveProject = useArchiveProject(activeOrgId ?? "");

  const isArchived = project.status === "archived";

  const handleOpen = () => {
    setActiveProjectId(project.id);
    navigate(`/projects/${project.id}`);
  };

  return (
    <div className="group relative rounded-xl border bg-card p-4 hover:border-primary/40 hover:shadow-sm transition-all cursor-pointer">
      {/* Card header */}
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-2.5 min-w-0" onClick={handleOpen}>
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary/10">
            {isArchived ? (
              <Archive className="h-4.5 w-4.5 text-primary/60" />
            ) : (
              <FolderOpen className="h-4.5 w-4.5 text-primary" />
            )}
          </div>
          <div className="min-w-0">
            <h3 className="font-semibold text-sm truncate leading-tight">{project.name}</h3>
            <p className="text-xs text-muted-foreground truncate">{project.slug}</p>
          </div>
        </div>

        <div className="flex items-center gap-1.5 shrink-0">
          <Badge variant="outline" className={`text-xs capitalize ${STATUS_COLORS[project.status]}`}>
            {project.status}
          </Badge>

          {project.current_user_role && ["owner", "manager"].includes(project.current_user_role) && (
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-7 w-7 opacity-0 group-hover:opacity-100 transition-opacity"
                  onClick={(e) => e.stopPropagation()}
                >
                  <MoreHorizontal className="h-4 w-4" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end">
                <DropdownMenuItem onClick={() => navigate(`/projects/${project.id}/settings`)}>
                  Settings
                </DropdownMenuItem>
                {!isArchived && (
                  <DropdownMenuItem
                    className="text-amber-600"
                    onClick={() => archiveProject.mutate(project.id)}
                  >
                    Archive
                  </DropdownMenuItem>
                )}
              </DropdownMenuContent>
            </DropdownMenu>
          )}
        </div>
      </div>

      {/* Description */}
      {project.description && (
        <p className="mt-3 text-xs text-muted-foreground line-clamp-2 leading-relaxed">
          {project.description}
        </p>
      )}

      {/* Footer */}
      <div className="mt-3 flex items-center gap-2">
        {project.current_user_role && (
          <span className="text-xs text-muted-foreground capitalize bg-muted/50 rounded-full px-2 py-0.5">
            {project.current_user_role}
          </span>
        )}
        <span className="text-xs text-muted-foreground ml-auto">
          {new Date(project.created_at).toLocaleDateString()}
        </span>
      </div>
    </div>
  );
}

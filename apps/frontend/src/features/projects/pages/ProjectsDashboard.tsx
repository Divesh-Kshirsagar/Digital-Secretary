import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, FolderOpen, Archive, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import { useOrgStore } from "@/features/organizations/store/orgStore";
import { useOrgProjects } from "../hooks/useProject";
import { ProjectCard } from "../components/ProjectCard";
import { ProjectCreation } from "./ProjectCreation";

export function ProjectsDashboard() {
  const activeOrgId = useOrgStore((s) => s.activeOrgId);
  const [search, setSearch] = useState("");
  const [showArchived, setShowArchived] = useState(false);
  const [showCreate, setShowCreate] = useState(false);
  const navigate = useNavigate();

  const { data: projects = [], isLoading } = useOrgProjects(activeOrgId ?? "", showArchived);

  const filtered = projects.filter((p) =>
    p.name.toLowerCase().includes(search.toLowerCase()) ||
    (p.description?.toLowerCase().includes(search.toLowerCase()) ?? false)
  );

  if (!activeOrgId) {
    return (
      <div className="flex flex-col items-center justify-center h-64 gap-3 text-muted-foreground">
        <FolderOpen className="h-10 w-10 opacity-40" />
        <p className="text-sm">Select or create an organization to manage projects.</p>
        <Button variant="outline" onClick={() => navigate("/organizations/new")}>
          Create Organization
        </Button>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6 max-w-5xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold">Projects</h1>
          <p className="text-sm text-muted-foreground mt-0.5">
            {projects.length} project{projects.length !== 1 ? "s" : ""} in this organization
          </p>
        </div>
        <Button onClick={() => setShowCreate(true)}>
          <Plus className="h-4 w-4 mr-2" />
          New Project
        </Button>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-4">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search projects..."
            className="pl-9"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <div className="flex items-center gap-2">
          <Switch
            id="show-archived"
            checked={showArchived}
            onCheckedChange={setShowArchived}
          />
          <Label htmlFor="show-archived" className="text-sm text-muted-foreground cursor-pointer">
            Show archived
          </Label>
        </div>
      </div>

      {/* Grid */}
      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-32 rounded-xl bg-muted/40 animate-pulse" />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 gap-4 text-muted-foreground">
          <FolderOpen className="h-12 w-12 opacity-30" />
          <div className="text-center">
            <p className="text-sm font-medium">
              {search ? "No projects match your search" : "No projects yet"}
            </p>
            <p className="text-xs mt-1">
              {search ? "Try a different search term" : "Create your first project to get started"}
            </p>
          </div>
          {!search && (
            <Button onClick={() => setShowCreate(true)}>
              <Plus className="h-4 w-4 mr-2" />
              Create Project
            </Button>
          )}
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {filtered.map((project) => (
            <ProjectCard key={project.id} project={project} />
          ))}
        </div>
      )}

      {showCreate && (
        <ProjectCreation
          orgId={activeOrgId}
          open={showCreate}
          onClose={() => setShowCreate(false)}
        />
      )}
    </div>
  );
}

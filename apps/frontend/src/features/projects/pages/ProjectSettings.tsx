import { useState } from "react";
import { useParams, useNavigate } from "react-router";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Settings, Users, Bot, Trash2, Save, Archive, RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Separator } from "@/components/ui/separator";
import { Switch } from "@/components/ui/switch";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  useProject,
  useUpdateProject,
  useArchiveProject,
  useRestoreProject,
  useDeleteProject,
  useSecretaryPreferences,
  useUpdateSecretaryPreferences,
} from "../hooks/useProject";
import { useOrgStore } from "@/features/organizations/store/orgStore";
import { useProjectStore } from "../store/projectStore";

const generalSchema = z.object({
  name: z.string().min(2, "Name must be at least 2 characters"),
  description: z.string().optional(),
});

type GeneralFormData = z.infer<typeof generalSchema>;

type TabId = "general" | "members" | "secretary" | "danger";

export function ProjectSettings() {
  const { projectId = "" } = useParams<{ projectId: string }>();
  const navigate = useNavigate();
  const activeOrgId = useOrgStore((s) => s.activeOrgId);
  const setActiveProjectId = useProjectStore((s) => s.setActiveProjectId);
  const [activeTab, setActiveTab] = useState<TabId>("general");
  const [saved, setSaved] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);

  const { data: project } = useProject(projectId);
  const updateProject = useUpdateProject(projectId, activeOrgId ?? "");
  const archiveProject = useArchiveProject(activeOrgId ?? "");
  const restoreProject = useRestoreProject(activeOrgId ?? "");
  const deleteProject = useDeleteProject(activeOrgId ?? "");

  const { data: secPrefs } = useSecretaryPreferences(projectId);
  const updateSecPrefs = useUpdateSecretaryPreferences(projectId);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<GeneralFormData>({
    resolver: zodResolver(generalSchema as any),
    values: { name: project?.name ?? "", description: project?.description ?? "" },
  });

  const onSaveGeneral = async (data: GeneralFormData) => {
    await updateProject.mutateAsync(data);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const onDelete = async () => {
    await deleteProject.mutateAsync(projectId);
    setActiveProjectId(null);
    navigate("/dashboard");
  };

  const tabs: { id: TabId; label: string; icon: React.ReactNode }[] = [
    { id: "general", label: "General", icon: <Settings className="h-3.5 w-3.5" /> },
    { id: "members", label: "Members", icon: <Users className="h-3.5 w-3.5" /> },
    { id: "secretary", label: "Secretary", icon: <Bot className="h-3.5 w-3.5" /> },
    { id: "danger", label: "Danger Zone", icon: <Trash2 className="h-3.5 w-3.5" /> },
  ];

  return (
    <div className="max-w-2xl mx-auto py-8 px-4 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-xl font-semibold">Project Settings</h1>
        <p className="text-sm text-muted-foreground mt-0.5">{project?.name}</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 border-b">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-1.5 px-3 py-2 text-sm font-medium transition-colors border-b-2 -mb-px ${
              activeTab === tab.id
                ? "border-primary text-primary"
                : "border-transparent text-muted-foreground hover:text-foreground"
            }`}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </div>

      {/* General tab */}
      {activeTab === "general" && (
        <form onSubmit={handleSubmit(onSaveGeneral)} className="space-y-5">
          <div className="rounded-xl border bg-card p-5 space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="proj-name">Project name</Label>
              <Input id="proj-name" {...register("name")} />
              {errors.name && <p className="text-xs text-destructive">{errors.name.message}</p>}
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="proj-desc">Description</Label>
              <Textarea id="proj-desc" rows={3} {...register("description")} />
            </div>
          </div>
          <div className="flex justify-end">
            <Button type="submit" disabled={isSubmitting}>
              <Save className="h-4 w-4 mr-2" />
              {saved ? "Saved!" : isSubmitting ? "Saving..." : "Save Changes"}
            </Button>
          </div>
        </form>
      )}

      {/* Members tab */}
      {activeTab === "members" && (
        <div className="text-center py-12 text-muted-foreground text-sm">
          Member management coming in Phase 2 UI. Use the backend API directly for now.
        </div>
      )}

      {/* Secretary tab */}
      {activeTab === "secretary" && secPrefs && (
        <div className="rounded-xl border bg-card p-5 space-y-5">
          <h2 className="text-sm font-semibold">AI Secretary Configuration</h2>

          <div className="space-y-1.5">
            <Label>AI Tone</Label>
            <Select
              defaultValue={secPrefs.ai_tone}
              onValueChange={(v) => updateSecPrefs.mutate({ ai_tone: v || undefined })}
            >
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="professional">Professional</SelectItem>
                <SelectItem value="casual">Casual</SelectItem>
                <SelectItem value="technical">Technical</SelectItem>
                <SelectItem value="concise">Concise</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-1.5">
            <Label>Autonomy Level</Label>
            <Select
              defaultValue={secPrefs.ai_autonomy_level}
              onValueChange={(v) => updateSecPrefs.mutate({ ai_autonomy_level: v as any })}
            >
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="manual">Manual — Respond to queries only</SelectItem>
                <SelectItem value="suggest">Suggest — AI suggests, you approve</SelectItem>
                <SelectItem value="full">Full — AI acts automatically</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="flex items-center justify-between">
            <div>
              <Label>Auto Capture</Label>
              <p className="text-xs text-muted-foreground mt-0.5">
                Automatically extract entities from messages
              </p>
            </div>
            <Switch
              checked={secPrefs.auto_capture}
              onCheckedChange={(v) => updateSecPrefs.mutate({ auto_capture: v })}
            />
          </div>
        </div>
      )}

      {/* Danger Zone tab */}
      {activeTab === "danger" && (
        <div className="space-y-4">
          {/* Archive / Restore */}
          <div className="rounded-xl border p-5 space-y-3">
            <h2 className="text-sm font-semibold">
              {project?.status === "archived" ? "Restore Project" : "Archive Project"}
            </h2>
            <p className="text-sm text-muted-foreground">
              {project?.status === "archived"
                ? "Restore this project to make it active again."
                : "Archiving hides the project but preserves all data."}
            </p>
            {project?.status === "archived" ? (
              <Button
                variant="outline"
                size="sm"
                onClick={() => restoreProject.mutate(projectId)}
                disabled={restoreProject.isPending}
              >
                <RotateCcw className="h-4 w-4 mr-2" />
                Restore Project
              </Button>
            ) : (
              <Button
                variant="outline"
                size="sm"
                className="border-amber-500/40 text-amber-700 hover:bg-amber-500/10"
                onClick={() => archiveProject.mutate(projectId)}
                disabled={archiveProject.isPending}
              >
                <Archive className="h-4 w-4 mr-2" />
                Archive Project
              </Button>
            )}
          </div>

          <Separator />

          {/* Delete */}
          <div className="rounded-xl border border-destructive/30 bg-destructive/5 p-5 space-y-3">
            <h2 className="text-sm font-semibold text-destructive">Delete Project</h2>
            <p className="text-sm text-muted-foreground">
              This will permanently soft-delete the project and all its data. Cannot be undone.
            </p>
            {confirmDelete ? (
              <div className="flex gap-2">
                <Button
                  variant="destructive"
                  size="sm"
                  onClick={onDelete}
                  disabled={deleteProject.isPending}
                >
                  {deleteProject.isPending ? "Deleting..." : "Yes, delete project"}
                </Button>
                <Button variant="ghost" size="sm" onClick={() => setConfirmDelete(false)}>
                  Cancel
                </Button>
              </div>
            ) : (
              <Button
                variant="outline"
                size="sm"
                className="border-destructive/40 text-destructive hover:bg-destructive hover:text-destructive-foreground"
                onClick={() => setConfirmDelete(true)}
              >
                <Trash2 className="h-4 w-4 mr-2" />
                Delete Project
              </Button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

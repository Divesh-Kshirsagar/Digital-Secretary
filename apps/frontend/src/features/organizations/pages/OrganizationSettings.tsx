import { useState } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Settings, Users, Trash2, Save } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Separator } from "@/components/ui/separator";
import { useOrganization, useUpdateOrganization, useDeleteOrganization } from "../hooks/useOrganization";
import { useOrgStore } from "../store/orgStore";

const schema = z.object({
  name: z.string().min(2, "Name must be at least 2 characters"),
  description: z.string().optional(),
});

type FormData = z.infer<typeof schema>;

export function OrganizationSettings() {
  const { orgId = "" } = useParams<{ orgId: string }>();
  const navigate = useNavigate();
  const { data: org, isLoading } = useOrganization(orgId);
  const updateOrg = useUpdateOrganization(orgId);
  const deleteOrg = useDeleteOrganization();
  const setActiveOrgId = useOrgStore((s) => s.setActiveOrgId);
  const [saved, setSaved] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({
    resolver: zodResolver(schema as any),
    values: { name: org?.name ?? "", description: org?.description ?? "" },
  });

  const onSave = async (data: FormData) => {
    await updateOrg.mutateAsync(data);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const onDelete = async () => {
    await deleteOrg.mutateAsync(orgId);
    setActiveOrgId(null);
    navigate("/dashboard");
  };

  if (isLoading) {
    return <div className="p-8 text-muted-foreground text-sm">Loading...</div>;
  }

  return (
    <div className="max-w-2xl mx-auto py-8 px-4 space-y-8">
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
          <Settings className="h-5 w-5 text-primary" />
        </div>
        <div>
          <h1 className="text-xl font-semibold">Organization Settings</h1>
          <p className="text-sm text-muted-foreground">{org?.slug}</p>
        </div>
      </div>

      {/* Nav tabs */}
      <div className="flex gap-1 border-b">
        <Link
          to={`/organizations/${orgId}/settings`}
          className="px-3 py-2 text-sm font-medium border-b-2 border-primary text-primary"
        >
          General
        </Link>
        <Link
          to={`/organizations/${orgId}/members`}
          className="px-3 py-2 text-sm font-medium text-muted-foreground hover:text-foreground flex items-center gap-1.5"
        >
          <Users className="h-3.5 w-3.5" />
          Members
        </Link>
      </div>

      {/* General settings */}
      <form onSubmit={handleSubmit(onSave)} className="space-y-5">
        <div className="rounded-xl border bg-card p-5 space-y-4">
          <h2 className="text-sm font-semibold">General</h2>

          <div className="space-y-1.5">
            <Label htmlFor="settings-name">Organization name</Label>
            <Input id="settings-name" {...register("name")} />
            {errors.name && (
              <p className="text-xs text-destructive">{errors.name.message}</p>
            )}
          </div>

          <div className="space-y-1.5">
            <Label htmlFor="settings-desc">Description</Label>
            <Textarea id="settings-desc" rows={3} {...register("description")} />
          </div>
        </div>

        <div className="flex justify-end">
          <Button type="submit" disabled={isSubmitting}>
            <Save className="h-4 w-4 mr-2" />
            {saved ? "Saved!" : isSubmitting ? "Saving..." : "Save Changes"}
          </Button>
        </div>
      </form>

      <Separator />

      {/* Danger zone */}
      <div className="rounded-xl border border-destructive/30 bg-destructive/5 p-5 space-y-4">
        <h2 className="text-sm font-semibold text-destructive">Danger Zone</h2>
        <p className="text-sm text-muted-foreground">
          Deleting this organization will remove all projects and data permanently. This cannot be undone.
        </p>
        {confirmDelete ? (
          <div className="flex gap-2">
            <Button
              variant="destructive"
              size="sm"
              onClick={onDelete}
              disabled={deleteOrg.isPending}
            >
              {deleteOrg.isPending ? "Deleting..." : "Yes, delete organization"}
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
            Delete Organization
          </Button>
        )}
      </div>
    </div>
  );
}

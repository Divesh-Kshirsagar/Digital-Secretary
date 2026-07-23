import { useState, useEffect } from "react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import type { Context, ContextTreeItem } from "../types";
import { ICONS } from "./ContextBadge";

interface ContextManagerProps {
  projectId: string;
  isOpen: boolean;
  onClose: () => void;
  onSave: (data: any) => Promise<void>;
  initialData?: Context | null;
  availableParents?: ContextTreeItem[];
}

// Flat list of contexts for parent dropdown, excluding itself and its children
const flattenContexts = (
  contexts: ContextTreeItem[],
  excludeId?: string,
  level: number = 0
): { id: string; name: string; level: number }[] => {
  let result: { id: string; name: string; level: number }[] = [];
  for (const ctx of contexts) {
    if (ctx.id === excludeId) continue;
    result.push({ id: ctx.id, name: ctx.name, level });
    if (ctx.children && ctx.children.length > 0) {
      result = result.concat(flattenContexts(ctx.children, excludeId, level + 1));
    }
  }
  return result;
};

const PREDEFINED_COLORS = [
  { label: "Blue", value: "#3b82f6" },
  { label: "Red", value: "#ef4444" },
  { label: "Green", value: "#22c55e" },
  { label: "Yellow", value: "#eab308" },
  { label: "Purple", value: "#a855f7" },
  { label: "Pink", value: "#ec4899" },
  { label: "Orange", value: "#f97316" },
  { label: "Teal", value: "#14b8a6" },
];

export function ContextManager({

  isOpen,
  onClose,
  onSave,
  initialData,
  availableParents = [],
}: ContextManagerProps) {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [color, setColor] = useState("");
  const [icon, setIcon] = useState("");
  const [parentId, setParentId] = useState<string>("none");
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen) {
      setName(initialData?.name || "");
      setDescription(initialData?.description || "");
      setColor(initialData?.color || "");
      setIcon(initialData?.icon || "");
      setParentId(initialData?.parent_id || "none");
      setError(null);
    }
  }, [isOpen, initialData]);

  const parentOptions = flattenContexts(availableParents, initialData?.id);

  const handleSave = async () => {
    if (!name.trim()) {
      setError("Name is required");
      return;
    }

    try {
      setIsSaving(true);
      setError(null);
      await onSave({
        name,
        description: description || undefined,
        color: color || undefined,
        icon: icon || undefined,
        parent_id: parentId === "none" ? null : parentId,
      });
      onClose();
    } catch (err: any) {
      setError(err.message || "Failed to save context");
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <Dialog open={isOpen} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>{initialData ? "Edit Context" : "Create Context"}</DialogTitle>
          <DialogDescription>
            Contexts help organize entities into functional groupings like sprints, phases, or modules.
          </DialogDescription>
        </DialogHeader>

        <div className="grid gap-4 py-4">
          {error && <p className="text-sm text-red-500">{error}</p>}
          
          <div className="grid gap-2">
            <Label htmlFor="name">Name</Label>
            <Input
              id="name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. V1 Launch, Q3 Sprint..."
              autoFocus
            />
          </div>

          <div className="grid gap-2">
            <Label htmlFor="parent">Parent Context (Optional)</Label>
            <Select value={parentId} onValueChange={(v) => setParentId(v || "")}>
              <SelectTrigger>
                <SelectValue placeholder="No parent (Root Level)" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="none">No parent (Root Level)</SelectItem>
                {parentOptions.map((opt) => (
                  <SelectItem key={opt.id} value={opt.id}>
                    {"— ".repeat(opt.level)}{opt.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="grid gap-2">
              <Label htmlFor="icon">Icon</Label>
              <Select value={icon} onValueChange={(v) => setIcon(v || "")}>
                <SelectTrigger>
                  <SelectValue placeholder="Select icon..." />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="none">None</SelectItem>
                  {Object.keys(ICONS).map((key) => {
                    const IconComponent = ICONS[key as keyof typeof ICONS];
                    return (
                      <SelectItem key={key} value={key}>
                        <div className="flex items-center gap-2">
                          <IconComponent className="size-4" />
                          <span className="capitalize">{key}</span>
                        </div>
                      </SelectItem>
                    );
                  })}
                </SelectContent>
              </Select>
            </div>

            <div className="grid gap-2">
              <Label htmlFor="color">Color</Label>
              <Select value={color} onValueChange={(val) => setColor(val || "")}>
                <SelectTrigger>
                  <SelectValue placeholder="Select color..." />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="none">Default</SelectItem>
                  {PREDEFINED_COLORS.map((c) => (
                    <SelectItem key={c.value} value={c.value}>
                      <div className="flex items-center gap-2">
                        <div 
                          className="size-3 rounded-full" 
                          style={{ backgroundColor: c.value }} 
                        />
                        <span>{c.label}</span>
                      </div>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          <div className="grid gap-2">
            <Label htmlFor="description">Description (Optional)</Label>
            <Textarea
              id="description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Context description or goals..."
              rows={3}
            />
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={onClose} disabled={isSaving}>
            Cancel
          </Button>
          <Button onClick={handleSave} disabled={isSaving || !name.trim()}>
            {isSaving ? "Saving..." : "Save Context"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

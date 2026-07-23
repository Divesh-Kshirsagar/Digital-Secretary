import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { useQueryClient, useMutation } from "@tanstack/react-query";
import { createEntityApiV1ProjectsProjectIdEntitiesPostMutation, updateEntityApiV1ProjectsProjectIdEntitiesEntityIdPatchMutation } from "@/client/@tanstack/react-query.gen";


import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Button } from "@/components/ui/button";

const entitySchema = z.object({
  title: z.string().min(1, "Title is required").max(255),
  type: z.enum(["TASK", "REQUIREMENT", "DECISION", "MEETING", "RISK", "REFERENCE", "NOTE"]),
  status: z.enum(["DRAFT", "TODO", "IN_PROGRESS", "REVIEW", "DONE", "CANCELLED"]),
  priority: z.enum(["LOW", "MEDIUM", "HIGH", "URGENT", "NONE"]),
});

type EntityFormValues = z.infer<typeof entitySchema>;

interface EntityEditorProps {
  projectId: string;
  contextId?: string;
  initialData?: any;
  onSuccess?: (entityId: string) => void;
  onCancel?: () => void;
}

export function EntityEditor({ projectId, contextId, initialData, onSuccess, onCancel }: EntityEditorProps) {
  const queryClient = useQueryClient();
  const isEditing = !!initialData;

  const form = useForm<EntityFormValues>({
    // @ts-ignore
    resolver: zodResolver(entitySchema),
    defaultValues: {
      title: initialData?.title || "",
      type: (initialData?.type as any) || "TASK",
      status: (initialData?.status as any) || "DRAFT",
      priority: (initialData?.priority as any) || "NONE",
    },
  });

  const createMutation = useMutation({
    ...createEntityApiV1ProjectsProjectIdEntitiesPostMutation(),
    onSuccess: (res: any) => {
      queryClient.invalidateQueries({ queryKey: ["listEntitiesApiV1ProjectsProjectIdEntitiesGet"] });
      onSuccess?.(res.data.id);
    },
  });

  const updateMutation = useMutation({
    ...updateEntityApiV1ProjectsProjectIdEntitiesEntityIdPatchMutation(),
    onSuccess: (res: any) => {
      queryClient.invalidateQueries({ queryKey: ["getEntityApiV1ProjectsProjectIdEntitiesEntityIdGet", initialData?.id] });
      queryClient.invalidateQueries({ queryKey: ["listEntitiesApiV1ProjectsProjectIdEntitiesGet"] });
      onSuccess?.(res.data.id);
    },
  });

  const onSubmit = (values: EntityFormValues) => {
    if (isEditing && initialData) {
      updateMutation.mutate({
        path: { project_id: projectId, entity_id: initialData.id },
        body: values,
      });
    } else {
      createMutation.mutate({
        path: { project_id: projectId },
        body: { ...values, context_id: contextId },
      });
    }
  };

  const isPending = createMutation.isPending || updateMutation.isPending;

  return (
    <Form {...form}>
      <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
        <FormField
          control={form.control}
          name="title"
          render={({ field }: { field: any }) => (
            <FormItem>
              <FormLabel>Title</FormLabel>
              <FormControl>
                <Input placeholder="E.g. Setup authentication..." {...field} />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <FormField
            control={form.control}
            name="type"
            render={({ field }: { field: any }) => (
              <FormItem>
                <FormLabel>Type</FormLabel>
                <Select onValueChange={field.onChange} defaultValue={field.value} disabled={isEditing}>
                  <FormControl>
                    <SelectTrigger><SelectValue placeholder="Select type" /></SelectTrigger>
                  </FormControl>
                  <SelectContent>
                    <SelectItem value="TASK">Task</SelectItem>
                    <SelectItem value="REQUIREMENT">Requirement</SelectItem>
                    <SelectItem value="DECISION">Decision</SelectItem>
                    <SelectItem value="MEETING">Meeting</SelectItem>
                    <SelectItem value="RISK">Risk</SelectItem>
                    <SelectItem value="REFERENCE">Reference</SelectItem>
                    <SelectItem value="NOTE">Note</SelectItem>
                  </SelectContent>
                </Select>
                <FormMessage />
              </FormItem>
            )}
          />
          <FormField
            control={form.control}
            name="status"
            render={({ field }: { field: any }) => (
              <FormItem>
                <FormLabel>Status</FormLabel>
                <Select onValueChange={field.onChange} defaultValue={field.value}>
                  <FormControl>
                    <SelectTrigger><SelectValue placeholder="Select status" /></SelectTrigger>
                  </FormControl>
                  <SelectContent>
                    <SelectItem value="DRAFT">Draft</SelectItem>
                    <SelectItem value="TODO">To Do</SelectItem>
                    <SelectItem value="IN_PROGRESS">In Progress</SelectItem>
                    <SelectItem value="REVIEW">Review</SelectItem>
                    <SelectItem value="DONE">Done</SelectItem>
                    <SelectItem value="CANCELLED">Cancelled</SelectItem>
                  </SelectContent>
                </Select>
                <FormMessage />
              </FormItem>
            )}
          />
          <FormField
            control={form.control}
            name="priority"
            render={({ field }: { field: any }) => (
              <FormItem>
                <FormLabel>Priority</FormLabel>
                <Select onValueChange={field.onChange} defaultValue={field.value}>
                  <FormControl>
                    <SelectTrigger><SelectValue placeholder="Select priority" /></SelectTrigger>
                  </FormControl>
                  <SelectContent>
                    <SelectItem value="NONE">None</SelectItem>
                    <SelectItem value="LOW">Low</SelectItem>
                    <SelectItem value="MEDIUM">Medium</SelectItem>
                    <SelectItem value="HIGH">High</SelectItem>
                    <SelectItem value="URGENT">Urgent</SelectItem>
                  </SelectContent>
                </Select>
                <FormMessage />
              </FormItem>
            )}
          />
        </div>
        <div className="flex justify-end gap-2 pt-4">
          {onCancel && (
            <Button type="button" variant="outline" onClick={onCancel}>
              Cancel
            </Button>
          )}
          <Button type="submit" disabled={isPending}>
            {isPending ? "Saving..." : isEditing ? "Update Entity" : "Create Entity"}
          </Button>
        </div>
      </form>
    </Form>
  );
}

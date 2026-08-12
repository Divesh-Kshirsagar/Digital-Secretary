import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Tag as TagIcon, X } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import type { TagResponse } from "@/client";
import {
	assignTagToEntityApiV1ProjectsProjectIdEntitiesEntityIdTagsPostMutation,
	listEntityTagsApiV1ProjectsProjectIdEntitiesEntityIdTagsGetOptions,
	listTagsApiV1ProjectsProjectIdTagsGetOptions,
	removeTagFromEntityApiV1ProjectsProjectIdEntitiesEntityIdTagsTagIdDeleteMutation,
} from "@/client/@tanstack/react-query.gen";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
	Command,
	CommandEmpty,
	CommandGroup,
	CommandInput,
	CommandItem,
	CommandList,
} from "@/components/ui/command";
import {
	Popover,
	PopoverContent,
	PopoverTrigger,
} from "@/components/ui/popover";
import { Skeleton } from "@/components/ui/skeleton";

interface EntityTagsProps {
	projectId: string;
	entityId: string;
}

export function EntityTags({ projectId, entityId }: EntityTagsProps) {
	const [open, setOpen] = useState(false);
	const queryClient = useQueryClient();

	const { data: tagsData, isLoading: isLoadingTags } = useQuery(
		listTagsApiV1ProjectsProjectIdTagsGetOptions({
			path: { project_id: projectId },
		}),
	);

	const { data: entityTagsData, isLoading: isLoadingEntityTags } = useQuery(
		listEntityTagsApiV1ProjectsProjectIdEntitiesEntityIdTagsGetOptions({
			path: { project_id: projectId, entity_id: entityId },
		}),
	);

	const assignTagMutation = useMutation({
		...assignTagToEntityApiV1ProjectsProjectIdEntitiesEntityIdTagsPostMutation(),
		onSuccess: () => {
			queryClient.invalidateQueries({
				queryKey: [
					"listEntityTagsApiV1ProjectsProjectIdEntitiesEntityIdTagsGet",
				],
			});
			toast.success("Tag assigned");
		},
		onError: () => {
			toast.error("Failed to assign tag");
		},
	});

	const removeTagMutation = useMutation({
		...removeTagFromEntityApiV1ProjectsProjectIdEntitiesEntityIdTagsTagIdDeleteMutation(),
		onSuccess: () => {
			queryClient.invalidateQueries({
				queryKey: [
					"listEntityTagsApiV1ProjectsProjectIdEntitiesEntityIdTagsGet",
				],
			});
			toast.success("Tag removed");
		},
		onError: () => {
			toast.error("Failed to remove tag");
		},
	});

	if (isLoadingTags || isLoadingEntityTags) {
		return <Skeleton className="h-8 w-full" />;
	}

	const allTags = tagsData?.data || [];
	const assignedEntityTags = entityTagsData?.data || [];
	const assignedTagIds = new Set(assignedEntityTags.map((et) => et.tag_id));

	const unassignedTags = allTags.filter((t) => !assignedTagIds.has(t.id));

	return (
		<div className="space-y-2">
			<div className="flex flex-wrap gap-2">
				{assignedEntityTags.map((et) => (
					<Badge
						key={et.id}
						variant="secondary"
						className="flex items-center gap-1 group"
						style={{
							backgroundColor: (et.tag.color || "blue") + "20",
							color: et.tag.color || "blue",
						}}
					>
						<TagIcon className="h-3 w-3" />
						{et.tag.name}
						<button
							className="ml-1 opacity-0 group-hover:opacity-100 transition-opacity focus:outline-none"
							onClick={() =>
								removeTagMutation.mutate({
									path: {
										project_id: projectId,
										entity_id: entityId,
										tag_id: et.tag_id,
									},
								})
							}
							disabled={removeTagMutation.isPending}
						>
							<X className="h-3 w-3 hover:text-destructive" />
						</button>
					</Badge>
				))}

				<Popover open={open} onOpenChange={setOpen}>
					<PopoverTrigger>
						<Button
							variant="outline"
							size="sm"
							className="h-6 text-xs px-2 py-0 border-dashed rounded-full"
						>
							<Plus className="h-3 w-3 mr-1" />
							Add Tag
						</Button>
					</PopoverTrigger>
					<PopoverContent className="p-0 w-48" align="start">
						<Command>
							<CommandInput placeholder="Search tags..." className="h-9" />
							<CommandList>
								<CommandEmpty>No tags found.</CommandEmpty>
								<CommandGroup>
									{unassignedTags.map((tag: TagResponse) => (
										<CommandItem
											key={tag.id}
											value={tag.name}
											onSelect={() => {
												assignTagMutation.mutate({
													path: { project_id: projectId, entity_id: entityId },
													body: { tag_id: tag.id },
												});
												setOpen(false);
											}}
											className="flex items-center gap-2"
										>
											<div
												className="h-2 w-2 rounded-full"
												style={{ backgroundColor: tag.color || "blue" }}
											/>
											{tag.name}
										</CommandItem>
									))}
								</CommandGroup>
							</CommandList>
						</Command>
					</PopoverContent>
				</Popover>
			</div>
		</div>
	);
}

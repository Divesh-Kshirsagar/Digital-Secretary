import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Trash2 } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import {
	createTagApiV1ProjectsProjectIdTagsPostMutation,
	deleteTagApiV1ProjectsProjectIdTagsTagIdDeleteMutation,
	listTagsApiV1ProjectsProjectIdTagsGetOptions,
} from "@/client/@tanstack/react-query.gen";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
	Card,
	CardContent,
	CardDescription,
	CardHeader,
	CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

interface TagManagerProps {
	projectId: string;
}

export function TagManager({ projectId }: TagManagerProps) {
	const queryClient = useQueryClient();
	const [newTagName, setNewTagName] = useState("");
	const [newTagColor, setNewTagColor] = useState("#3b82f6"); // default blue-500

	const { data, isLoading } = useQuery(
		listTagsApiV1ProjectsProjectIdTagsGetOptions({
			path: { project_id: projectId },
		}),
	);

	const createMutation = useMutation({
		...createTagApiV1ProjectsProjectIdTagsPostMutation(),
		onSuccess: () => {
			queryClient.invalidateQueries({
				queryKey: ["listTagsApiV1ProjectsProjectIdTagsGet"],
			});
			setNewTagName("");
			toast.success("Tag created");
		},
		onError: () => {
			toast.error("Failed to create tag. It might already exist.");
		},
	});

	const deleteMutation = useMutation({
		...deleteTagApiV1ProjectsProjectIdTagsTagIdDeleteMutation(),
		onSuccess: () => {
			queryClient.invalidateQueries({
				queryKey: ["listTagsApiV1ProjectsProjectIdTagsGet"],
			});
			queryClient.invalidateQueries({
				queryKey: [
					"listEntityTagsApiV1ProjectsProjectIdEntitiesEntityIdTagsGet",
				],
			});
			toast.success("Tag deleted");
		},
		onError: () => {
			toast.error("Failed to delete tag");
		},
	});

	const tags = data?.data || [];

	return (
		<Card>
			<CardHeader>
				<CardTitle>Project Tags</CardTitle>
				<CardDescription>
					Manage custom tags to categorize entities within your project.
				</CardDescription>
			</CardHeader>
			<CardContent className="space-y-6">
				{/* Create Tag Form */}
				<div className="flex items-end gap-4">
					<div className="space-y-2 flex-1">
						<Label htmlFor="tag-name">Tag Name</Label>
						<Input
							id="tag-name"
							placeholder="e.g. Frontend, High Priority, Bug"
							value={newTagName}
							onChange={(e) => setNewTagName(e.target.value)}
							onKeyDown={(e) => {
								if (e.key === "Enter" && newTagName) {
									createMutation.mutate({
										path: { project_id: projectId },
										body: { name: newTagName, color: newTagColor },
									});
								}
							}}
						/>
					</div>
					<div className="space-y-2">
						<Label htmlFor="tag-color">Color</Label>
						<Input
							id="tag-color"
							type="color"
							value={newTagColor}
							onChange={(e) => setNewTagColor(e.target.value)}
							className="h-10 w-16 p-1 cursor-pointer"
						/>
					</div>
					<Button
						onClick={() =>
							createMutation.mutate({
								path: { project_id: projectId },
								body: { name: newTagName, color: newTagColor },
							})
						}
						disabled={!newTagName || createMutation.isPending}
					>
						<Plus className="h-4 w-4 mr-2" />
						Add Tag
					</Button>
				</div>

				{/* Tag List */}
				<div className="border rounded-md">
					{isLoading ? (
						<div className="p-4 text-sm text-muted-foreground text-center">
							Loading tags...
						</div>
					) : tags.length === 0 ? (
						<div className="p-4 text-sm text-muted-foreground text-center italic">
							No tags created yet.
						</div>
					) : (
						<div className="divide-y">
							{tags.map((tag) => (
								<div
									key={tag.id}
									className="flex items-center justify-between p-3 hover:bg-muted/50 transition-colors"
								>
									<div className="flex items-center gap-3">
										<div
											className="h-4 w-4 rounded-full border shadow-sm"
											style={{ backgroundColor: tag.color || "blue" }}
										/>
										<Badge
											variant="secondary"
											className="font-medium bg-transparent border shadow-sm"
											style={{
												color: tag.color || "blue",
												borderColor: (tag.color || "blue") + "50",
											}}
										>
											{tag.name}
										</Badge>
									</div>
									<Button
										variant="ghost"
										size="sm"
										className="text-destructive hover:bg-destructive/10 hover:text-destructive"
										onClick={() =>
											deleteMutation.mutate({
												path: { project_id: projectId, tag_id: tag.id },
											})
										}
										disabled={deleteMutation.isPending}
									>
										<Trash2 className="h-4 w-4" />
									</Button>
								</div>
							))}
						</div>
					)}
				</div>
			</CardContent>
		</Card>
	);
}

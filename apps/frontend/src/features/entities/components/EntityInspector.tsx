import { useQuery } from "@tanstack/react-query";
import { format } from "date-fns";
import { getEntityApiV1ProjectsProjectIdEntitiesEntityIdGetOptions } from "@/client/@tanstack/react-query.gen";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { RelationshipGraphModal } from "@/features/relationships/components/RelationshipGraphModal";
import { RelationshipPanel } from "@/features/relationships/components/RelationshipPanel";
import { RelationshipPicker } from "@/features/relationships/components/RelationshipPicker";
import { EntityTags } from "@/features/tags/components/EntityTags";

interface EntityInspectorProps {
	projectId: string;
	entityId: string;
}

export function EntityInspector({ projectId, entityId }: EntityInspectorProps) {
	const { data, isLoading, error } = useQuery(
		getEntityApiV1ProjectsProjectIdEntitiesEntityIdGetOptions({
			path: { project_id: projectId, entity_id: entityId },
		}),
	);

	if (isLoading) {
		return (
			<Card className="rounded-none border-x-0 border-y-0 shadow-none h-full bg-transparent">
				<CardHeader className="px-4 py-3">
					<Skeleton className="h-6 w-32" />
				</CardHeader>
				<CardContent className="px-4 space-y-4">
					<Skeleton className="h-4 w-full" />
					<Skeleton className="h-4 w-3/4" />
					<Skeleton className="h-24 w-full mt-4" />
				</CardContent>
			</Card>
		);
	}

	const entity = data?.data;

	if (error || !entity) {
		return (
			<div className="p-4 text-center text-sm text-destructive">
				Failed to load entity details.
			</div>
		);
	}

	return (
		<Card className="rounded-none border-x-0 border-y-0 shadow-none h-full bg-transparent flex flex-col">
			<CardHeader className="px-4 py-3 border-b flex flex-row items-center justify-between sticky top-0 bg-background/95 backdrop-blur z-10">
				<CardTitle className="text-sm font-semibold tracking-tight truncate mr-2">
					Inspector
				</CardTitle>
			</CardHeader>

			<CardContent className="px-4 py-4 flex-1 overflow-auto space-y-6">
				{/* Core Info */}
				<div className="space-y-3">
					<h3 className="text-lg font-semibold leading-tight">
						{entity.title}
					</h3>

					<div className="flex flex-wrap gap-2">
						<Badge
							variant="outline"
							className="text-[10px] uppercase font-mono"
						>
							{entity.type}
						</Badge>
						<Badge variant="secondary" className="text-[10px] uppercase">
							{entity.status}
						</Badge>
						<Badge
							variant={
								entity.priority === "HIGH" || entity.priority === "URGENT"
									? "destructive"
									: "default"
							}
							className="text-[10px] uppercase"
						>
							{entity.priority}
						</Badge>
					</div>

					<div className="text-xs text-muted-foreground mt-2 space-y-1">
						<p>Created: {format(new Date(entity.created_at), "PP p")}</p>
						<p>Updated: {format(new Date(entity.updated_at), "PP p")}</p>
					</div>
				</div>

				{/* Entity Tags */}
				<div className="space-y-2">
					<h4 className="text-xs font-semibold uppercase text-muted-foreground tracking-wider">
						Tags
					</h4>
					<EntityTags projectId={projectId} entityId={entityId} />
				</div>

				{/* Schedule */}
				<div className="space-y-2">
					<h4 className="text-xs font-semibold uppercase text-muted-foreground tracking-wider">
						Schedule
					</h4>
					{entity.schedule?.start_date || entity.schedule?.due_date ? (
						<div className="text-sm space-y-1 bg-muted/30 p-2 rounded-md border">
							{entity.schedule.start_date && (
								<div className="flex justify-between">
									<span className="text-muted-foreground">Start:</span>
									<span>
										{format(new Date(entity.schedule.start_date), "PP")}
									</span>
								</div>
							)}
							{entity.schedule.due_date && (
								<div className="flex justify-between">
									<span className="text-muted-foreground">Due:</span>
									<span>
										{format(new Date(entity.schedule.due_date), "PP")}
									</span>
								</div>
							)}
						</div>
					) : (
						<p className="text-xs text-muted-foreground italic">
							No schedule set
						</p>
					)}
				</div>

				{/* Assignments */}
				<div className="space-y-2">
					<h4 className="text-xs font-semibold uppercase text-muted-foreground tracking-wider">
						Assignments
					</h4>
					{entity.assignments && entity.assignments.length > 0 ? (
						<ul className="text-sm space-y-1">
							{entity.assignments.map((assignment: any) => (
								<li
									key={assignment.id}
									className="flex justify-between items-center bg-muted/30 p-2 rounded-md border"
								>
									<span className="font-medium truncate max-w-[120px]">
										{assignment.user_id.split("-")[0]}...
									</span>
									<Badge variant="outline" className="text-[10px]">
										{assignment.role}
									</Badge>
								</li>
							))}
						</ul>
					) : (
						<p className="text-xs text-muted-foreground italic">Unassigned</p>
					)}
				</div>

				{/* Relationships */}
				<div className="space-y-4 pt-4 border-t">
					<h4 className="text-xs font-semibold uppercase text-muted-foreground tracking-wider">
						Relationships
					</h4>
					<RelationshipGraphModal projectId={projectId} entityId={entityId} />
					<RelationshipPicker projectId={projectId} sourceEntityId={entityId} />
					<RelationshipPanel projectId={projectId} entityId={entityId} />
				</div>
			</CardContent>
		</Card>
	);
}

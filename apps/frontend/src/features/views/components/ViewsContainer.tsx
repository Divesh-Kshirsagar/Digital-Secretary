import { useEffect, useState } from "react";
import { useParams } from "react-router";
import type { FilterCondition } from "@/client/types.gen";
import { Skeleton } from "@/components/ui/skeleton";
import { FilterBuilder } from "@/features/query/components/FilterBuilder";
import { useQueryEntities } from "@/features/query/hooks/useQueryEntities";
import { useProjectViews } from "../hooks/useViews";
import { LayoutEngine } from "./LayoutEngine";
import { ViewHeader } from "./ViewHeader";

interface ViewsContainerProps {
	contextId?: string;
	onSelectEntity: (entityId: string) => void;
}

export function ViewsContainer({
	contextId,
	onSelectEntity,
}: ViewsContainerProps) {
	const { projectId } = useParams<{ projectId: string }>();
	const [activeViewId, setActiveViewId] = useState<string | null>(null);

	const { data: viewsResponse, isLoading: viewsLoading } = useProjectViews(
		projectId!,
		contextId,
	);
	const views: any[] = Array.isArray(viewsResponse)
		? viewsResponse
		: (viewsResponse as any)?.data || [];

	// Automatically select the first view if none is selected
	useEffect(() => {
		if (views.length > 0 && !activeViewId) {
			setActiveViewId(views[0].id);
		}
	}, [views, activeViewId]);

	const activeView = views.find((v: any) => v.id === activeViewId) || null;

	const [filters, setFilters] = useState<FilterCondition[]>([]);

	const {
		data: entitiesResponse,
		isLoading: entitiesLoading,
		error,
	} = useQueryEntities(projectId!, filters, contextId);

	const entities: any[] = Array.isArray(entitiesResponse)
		? entitiesResponse
		: (entitiesResponse as any)?.data || [];

	console.log("DEBUG entitiesResponse:", entitiesResponse);
	console.log("DEBUG entities:", entities);

	if (viewsLoading) {
		return <Skeleton className="h-10 w-full mb-4" />;
	}

	return (
		<div className="flex flex-col h-full overflow-hidden border rounded-md bg-white">
			<ViewHeader
				views={views}
				activeViewId={activeViewId}
				onViewChange={setActiveViewId}
			/>
			<div className="px-4 pt-2">
				<FilterBuilder filters={filters} onChange={setFilters} />
			</div>
			<div className="flex-1 overflow-auto">
				{entitiesLoading ? (
					<div className="space-y-2 p-4">
						<Skeleton className="h-8 w-full" />
						<Skeleton className="h-8 w-full" />
						<Skeleton className="h-8 w-full" />
					</div>
				) : error ? (
					<div className="p-8 text-center text-red-500">
						Error loading entities: {String(error)}
					</div>
				) : (
					<LayoutEngine
						entities={entities}
						view={activeView}
						onSelectEntity={onSelectEntity}
					/>
				)}
			</div>
		</div>
	);
}

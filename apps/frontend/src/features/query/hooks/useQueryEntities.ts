import { useQuery } from "@tanstack/react-query";
import { queryEntitiesApiV1ProjectsProjectIdEntitiesQueryPost } from "@/client/sdk.gen";
import type { FilterCondition, QueryRequest } from "@/client/types.gen";

export function useQueryEntities(
	projectId: string,
	filters: FilterCondition[] = [],
	contextId?: string,
) {
	// Automatically append context filter if contextId is provided
	const activeFilters = [...filters];
	if (contextId) {
		activeFilters.push({
			field: "context_id",
			operator: "eq",
			value: contextId,
		});
	}

	const queryPayload: QueryRequest = {
		filters: activeFilters,
		sort: [],
		logical_operator: "AND",
		limit: 50,
	};

	return useQuery({
		queryKey: ["entities", "query", projectId, activeFilters],
		queryFn: async () => {
			const { data, error } =
				await queryEntitiesApiV1ProjectsProjectIdEntitiesQueryPost({
					path: { project_id: projectId },
					body: queryPayload,
				});

			if (error) {
				throw error;
			}
			return data;
		},
	});
}

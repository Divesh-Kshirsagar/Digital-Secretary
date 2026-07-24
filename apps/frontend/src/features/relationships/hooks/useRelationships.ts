import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
	createNewRelationshipProjectsProjectIdRelationshipsPostMutation,
	getNeighborsProjectsProjectIdEntitiesEntityIdNeighborsGetOptions,
} from "../../../client/@tanstack/react-query.gen";

export function useEntityNeighbors(projectId: string, entityId: string) {
	return useQuery({
		...getNeighborsProjectsProjectIdEntitiesEntityIdNeighborsGetOptions({
			path: {
				project_id: projectId,
				entity_id: entityId,
			},
		}),
		enabled: !!projectId && !!entityId,
	});
}

export function useCreateRelationship() {
	const queryClient = useQueryClient();

	return useMutation({
		...createNewRelationshipProjectsProjectIdRelationshipsPostMutation(),
		onSuccess: (res: any) => {
			const data = res.data || res;
			// Invalidate neighborhood queries for both source and target entities
			queryClient.invalidateQueries({
				queryKey: [
					"getNeighborsProjectsProjectIdEntitiesEntityIdNeighborsGet",
					data.project_id,
					data.source_entity_id,
				],
			});
			queryClient.invalidateQueries({
				queryKey: [
					"getNeighborsProjectsProjectIdEntitiesEntityIdNeighborsGet",
					data.project_id,
					data.target_entity_id,
				],
			});
		},
	});
}

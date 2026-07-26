import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
	createViewApiV1ProjectsProjectIdViewsPostMutation,
	deleteViewApiV1ProjectsProjectIdViewsViewIdDeleteMutation,
	listViewsApiV1ProjectsProjectIdViewsGetOptions,
	updateViewApiV1ProjectsProjectIdViewsViewIdPatchMutation,
} from "../../../client/@tanstack/react-query.gen";

export function useProjectViews(projectId: string, contextId?: string) {
	return useQuery({
		...listViewsApiV1ProjectsProjectIdViewsGetOptions({
			path: { project_id: projectId },
			...(contextId ? { query: { context_id: contextId } } : {}),
		}),
		enabled: !!projectId,
	});
}

export function useCreateView() {
	const queryClient = useQueryClient();

	return useMutation({
		...createViewApiV1ProjectsProjectIdViewsPostMutation(),
		onSuccess: () => {
			queryClient.invalidateQueries({
				queryKey: ["listViewsApiV1ProjectsProjectIdViewsGet"],
			});
		},
	});
}

export function useUpdateView() {
	const queryClient = useQueryClient();

	return useMutation({
		...updateViewApiV1ProjectsProjectIdViewsViewIdPatchMutation(),
		onSuccess: () => {
			queryClient.invalidateQueries({
				queryKey: ["listViewsApiV1ProjectsProjectIdViewsGet"],
			});
		},
	});
}

export function useDeleteView() {
	const queryClient = useQueryClient();

	return useMutation({
		...deleteViewApiV1ProjectsProjectIdViewsViewIdDeleteMutation(),
		onSuccess: () => {
			queryClient.invalidateQueries({
				queryKey: ["listViewsApiV1ProjectsProjectIdViewsGet"],
			});
		},
	});
}

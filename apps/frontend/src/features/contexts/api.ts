import {
	createContextApiV1ProjectsProjectIdContextsPost,
	deleteContextApiV1ProjectsProjectIdContextsContextIdDelete,
	listContextsApiV1ProjectsProjectIdContextsGet,
	updateContextApiV1ProjectsProjectIdContextsContextIdPatch,
} from "@/client/sdk.gen";
import type {
	Context,
	ContextTreeItem,
	CreateContextPayload,
	UpdateContextPayload,
} from "./types";

export const getContexts = async (projectId: string, tree: boolean = true) => {
	const res = await listContextsApiV1ProjectsProjectIdContextsGet({
		path: { project_id: projectId },
		query: { tree } as any,
	});
	return (res.data as any)?.data as ContextTreeItem[] | Context[];
};

export const createContext = async (
	projectId: string,
	data: CreateContextPayload,
) => {
	const res = await createContextApiV1ProjectsProjectIdContextsPost({
		path: { project_id: projectId },
		body: data as any,
	});
	return (res.data as any)?.data as Context;
};

export const updateContext = async (
	projectId: string,
	contextId: string,
	data: UpdateContextPayload,
) => {
	const res = await updateContextApiV1ProjectsProjectIdContextsContextIdPatch({
		path: { project_id: projectId, context_id: contextId },
		body: data as any,
	});
	return (res.data as any)?.data as Context;
};

export const deleteContext = async (projectId: string, contextId: string) => {
	const res = await deleteContextApiV1ProjectsProjectIdContextsContextIdDelete({
		path: { project_id: projectId, context_id: contextId },
	});
	return res.data;
};

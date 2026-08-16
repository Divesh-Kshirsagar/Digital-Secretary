import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, Plus, X, Activity as ActivityIcon } from "lucide-react";
import { useState } from "react";
import { Navigate, useParams } from "react-router";
import {
	getEntityApiV1ProjectsProjectIdEntitiesEntityIdGetOptions,
	getProjectApiV1ProjectsProjectIdGetOptions,
} from "@/client/@tanstack/react-query.gen";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { ContextExplorer } from "@/features/contexts/components/ContextExplorer";
import { EntityEditor } from "@/features/entities/components/EntityEditor";
import { EntityInspector } from "@/features/entities/components/EntityInspector";
import { MarkdownEditor } from "@/features/entities/components/MarkdownEditor";
import { ViewsContainer } from "@/features/views/components/ViewsContainer";
import { ProjectHealthBanner } from "../components/ProjectHealthBanner";
import { ProjectActivityFeed } from "../components/ProjectActivityFeed";

export function ProjectWorkspace() {
	const { projectId } = useParams<{ projectId: string }>();
	const [selectedContextId, setSelectedContextId] = useState<string | null>(
		null,
	);
	const [selectedEntityId, setSelectedEntityId] = useState<string | null>(null);
	const [isCreatingEntity, setIsCreatingEntity] = useState(false);
	const [isEditingEntity, setIsEditingEntity] = useState(false);
	const [showActivity, setShowActivity] = useState(false);

	const { data: projectResponse, isLoading: projectLoading } = useQuery({
		...getProjectApiV1ProjectsProjectIdGetOptions({
			path: { project_id: projectId! },
		}),
		enabled: !!projectId,
	});

	const project = projectResponse?.data;

	// Fetch selected entity details if one is selected
	const { data: entityResponse, isLoading: entityLoading } = useQuery({
		...getEntityApiV1ProjectsProjectIdEntitiesEntityIdGetOptions({
			path: { project_id: projectId!, entity_id: selectedEntityId! },
		}),
		enabled: !!selectedEntityId && !!projectId,
	});

	const entity = entityResponse?.data;

	if (!projectId) {
		return <Navigate to="/projects" replace />;
	}

	return (
		<div className="flex flex-1 h-full overflow-hidden">
			{/* Context Sidebar on the left */}
			<ContextExplorer
				projectId={projectId}
				selectedContextId={selectedContextId}
				onSelectContext={(id) => {
					setSelectedContextId(id);
					setSelectedEntityId(null);
					setIsCreatingEntity(false);
					setIsEditingEntity(false);
				}}
			/>

			{/* Main Workspace Area */}
			<div className="flex-1 bg-background flex flex-col min-w-0">
				<header className="h-14 shrink-0 flex items-center justify-between px-6 border-b border-border bg-card/50">
					<div className="flex items-center gap-4">
						{selectedEntityId && (
							<Button
								variant="ghost"
								size="icon"
								onClick={() => setSelectedEntityId(null)}
							>
								<ArrowLeft className="size-4" />
							</Button>
						)}
						{projectLoading ? (
							<div className="h-4 w-32 bg-muted animate-pulse rounded" />
						) : (
							<h2 className="font-semibold text-lg truncate">
								{selectedEntityId
									? entity?.title || "Entity Details"
									: project?.name}
							</h2>
						)}
					</div>

					<div className="flex items-center gap-2">
						{!selectedEntityId && (
							<Button
								size="sm"
								variant={showActivity ? "secondary" : "ghost"}
								onClick={() => setShowActivity(!showActivity)}
							>
								<ActivityIcon className="size-4 mr-1.5" />
								Activity
							</Button>
						)}

						{!selectedEntityId && !isCreatingEntity && (
							<Button size="sm" onClick={() => setIsCreatingEntity(true)}>
								<Plus className="size-4 mr-2" />
								New Entity
							</Button>
						)}
						{selectedEntityId && !isEditingEntity && (
							<Button
								size="sm"
								variant="outline"
								onClick={() => setIsEditingEntity(true)}
							>
								Edit Entity Metadata
							</Button>
						)}
					</div>
				</header>
				
				<ProjectHealthBanner projectId={projectId} />

				<div className="flex-1 overflow-auto flex">
					<div className="flex-1 p-6 flex flex-col min-w-0 overflow-y-auto">
						{isCreatingEntity ? (
							<div className="max-w-3xl mx-auto w-full">
								<div className="flex items-center justify-between mb-6">
									<h3 className="text-xl font-semibold">Create New Entity</h3>
									<Button
										variant="ghost"
										size="icon"
										onClick={() => setIsCreatingEntity(false)}
									>
										<X className="size-4" />
									</Button>
								</div>
								<EntityEditor
									projectId={projectId}
									contextId={selectedContextId || undefined}
									onSuccess={(newId) => {
										setIsCreatingEntity(false);
										setSelectedEntityId(newId);
									}}
									onCancel={() => setIsCreatingEntity(false)}
								/>
							</div>
						) : selectedEntityId ? (
							entityLoading ? (
								<div className="space-y-4 max-w-4xl mx-auto w-full">
									<Skeleton className="h-10 w-3/4" />
									<Skeleton className="h-[400px] w-full" />
								</div>
							) : (
								<div className="max-w-5xl mx-auto w-full flex flex-col h-full space-y-6">
									{isEditingEntity ? (
										<div className="border p-4 rounded-md bg-card">
											<div className="flex justify-between items-center mb-4">
												<h4 className="font-medium">Edit Metadata</h4>
											</div>
											<EntityEditor
												projectId={projectId}
												initialData={entity}
												onSuccess={() => setIsEditingEntity(false)}
												onCancel={() => setIsEditingEntity(false)}
											/>
										</div>
									) : null}

									<div className="flex-1 flex flex-col gap-6">
										<MarkdownEditor
											projectId={projectId}
											entityId={selectedEntityId}
											initialContent={entity?.document?.content || ""}
										/>
									</div>
								</div>
							)
						) : (
							<div className="max-w-6xl mx-auto w-full space-y-6">
								<div className="flex justify-between items-end">
									<div>
										<h3 className="text-2xl font-bold tracking-tight">
											Entities
										</h3>
										<p className="text-muted-foreground">
											{selectedContextId
												? "Viewing entities in the selected context."
												: "Viewing all entities in the project."}
										</p>
									</div>
								</div>
								<ViewsContainer
									contextId={selectedContextId || undefined}
									onSelectEntity={(id) => setSelectedEntityId(id)}
								/>
							</div>
						)}
					</div>

					{selectedEntityId && (
						<aside className="w-80 border-l shrink-0 overflow-y-auto bg-card">
							<EntityInspector
								projectId={projectId}
								entityId={selectedEntityId}
							/>
						</aside>
					)}

					{!selectedEntityId && showActivity && (
						<aside className="w-80 border-l shrink-0 flex flex-col bg-card">
							<div className="h-10 px-4 flex items-center justify-between border-b text-xs font-semibold text-muted-foreground uppercase tracking-wider">
								<span>Project Activity</span>
								<Button
									variant="ghost"
									size="icon"
									className="size-6"
									onClick={() => setShowActivity(false)}
								>
									<X className="size-3.5" />
								</Button>
							</div>
							<div className="flex-1 overflow-hidden">
								<ProjectActivityFeed projectId={projectId} />
							</div>
						</aside>
					)}
				</div>
			</div>
		</div>
	);
}

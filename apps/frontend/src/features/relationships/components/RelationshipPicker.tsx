import { useQuery } from "@tanstack/react-query";
import { Loader2 } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { listEntitiesApiV1ProjectsProjectIdEntitiesGetOptions } from "../../../client/@tanstack/react-query.gen";
import type { RelationshipType } from "../../../client/types.gen";
import { useCreateRelationship } from "../hooks/useRelationships";

interface RelationshipPickerProps {
	projectId: string;
	sourceEntityId: string;
}

const RELATIONSHIP_TYPES: RelationshipType[] = [
	"DEPENDS_ON",
	"BLOCKS",
	"IMPLEMENTS",
	"REFERENCES",
	"MENTIONS",
	"AFFECTS",
	"RELATED_TO",
];

export function RelationshipPicker({
	projectId,
	sourceEntityId,
}: RelationshipPickerProps) {
	const [targetEntityId, setTargetEntityId] = useState("");
	const [relationshipType, setRelationshipType] =
		useState<RelationshipType>("DEPENDS_ON");
	const [error, setError] = useState<string | null>(null);

	const { data: entitiesData, isLoading: isLoadingEntities } = useQuery({
		...listEntitiesApiV1ProjectsProjectIdEntitiesGetOptions({
			path: { project_id: projectId },
		}),
		enabled: !!projectId,
	});

	const { mutate: createEdge, isPending } = useCreateRelationship();

	const handleCreate = (e: React.FormEvent) => {
		e.preventDefault();
		if (!targetEntityId) return;
		setError(null);

		createEdge(
			{
				path: { project_id: projectId },
				body: {
					source_entity_id: sourceEntityId,
					target_entity_id: targetEntityId,
					relationship_type: relationshipType,
				},
			} as any,
			{
				onSuccess: () => {
					setTargetEntityId("");
					toast.success("Relationship created successfully");
				},
				onError: (err: any) => {
					const msg =
						err?.detail ||
						err?.error?.detail ||
						err?.message ||
						"Failed to create relationship. It might be a duplicate or cause a cycle.";
					setError(msg);
					toast.error(msg);
				},
			},
		);
	};

	const availableEntities =
		((entitiesData as any)?.data || entitiesData || [])?.filter(
			(e: any) => e.id !== sourceEntityId,
		) || [];

	return (
		<form
			onSubmit={handleCreate}
			className="p-4 bg-slate-50 border border-slate-200 rounded-md space-y-4"
		>
			<h3 className="text-sm font-semibold text-slate-800">Add Relationship</h3>

			{error && (
				<div className="p-3 text-sm text-red-700 bg-red-50 border border-red-200 rounded-md">
					{error}
				</div>
			)}

			<div className="flex flex-col md:flex-row gap-3">
				<div className="flex-1 space-y-1">
					<label
						htmlFor="relationshipType"
						className="text-xs font-medium text-slate-600"
					>
						Relationship Type
					</label>
					<select
						id="relationshipType"
						value={relationshipType}
						onChange={(e) =>
							setRelationshipType(e.target.value as RelationshipType)
						}
						className="w-full text-sm p-2 border border-slate-300 rounded-md bg-white focus:outline-none focus:ring-2 focus:ring-blue-500"
						disabled={isPending}
					>
						{RELATIONSHIP_TYPES.map((type) => (
							<option key={type} value={type}>
								{type.replace(/_/g, " ")}
							</option>
						))}
					</select>
				</div>

				<div className="flex-1 space-y-1">
					<label
						htmlFor="targetEntityId"
						className="text-xs font-medium text-slate-600"
					>
						Target Entity
					</label>
					<select
						id="targetEntityId"
						value={targetEntityId}
						onChange={(e) => setTargetEntityId(e.target.value)}
						className="w-full text-sm p-2 border border-slate-300 rounded-md bg-white focus:outline-none focus:ring-2 focus:ring-blue-500"
						disabled={isPending || isLoadingEntities}
						required
					>
						<option value="" disabled>
							{isLoadingEntities
								? "Loading entities..."
								: "Select an entity..."}
						</option>
						{availableEntities.map((entity: any) => (
							<option key={entity.id} value={entity.id}>
								{entity.title} ({entity.type})
							</option>
						))}
					</select>
				</div>
			</div>

			<button
				type="submit"
				disabled={isPending || !targetEntityId}
				className="w-full md:w-auto px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
			>
				{isPending ? (
					<>
						<Loader2 className="w-4 h-4 animate-spin" /> Adding...
					</>
				) : (
					"Add Relationship"
				)}
			</button>
		</form>
	);
}

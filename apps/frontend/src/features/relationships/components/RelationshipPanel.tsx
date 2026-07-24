import { ArrowLeft, ArrowRight } from "lucide-react";
import { Link } from "react-router";
import { useEntityNeighbors } from "../hooks/useRelationships";

interface RelationshipPanelProps {
	projectId: string;
	entityId: string;
}

export function RelationshipPanel({
	projectId,
	entityId,
}: RelationshipPanelProps) {
	const {
		data: neighborsData,
		isLoading,
		isError,
	} = useEntityNeighbors(projectId, entityId);

	if (isLoading)
		return (
			<div className="animate-pulse bg-slate-50 p-4 rounded-md">
				Loading relationships...
			</div>
		);

	const neighborhood = (neighborsData as any)?.data || neighborsData;

	if (
		isError ||
		!neighborhood ||
		(!neighborhood.incoming && !neighborhood.outgoing)
	)
		return <div className="text-red-500">Failed to load relationships.</div>;

	const incoming = neighborhood.incoming || [];
	const outgoing = neighborhood.outgoing || [];

	if (incoming.length === 0 && outgoing.length === 0) {
		return (
			<div className="text-sm text-slate-500 italic p-4 bg-slate-50 rounded-md border border-slate-100">
				No relationships found for this entity.
			</div>
		);
	}

	return (
		<div className="flex flex-col gap-6">
			{/* Outgoing (This entity -> Target) */}
			{outgoing.length > 0 && (
				<div>
					<h3 className="text-sm font-semibold text-slate-900 mb-3 flex items-center gap-2">
						<ArrowRight className="w-4 h-4 text-slate-400" />
						Outgoing Relationships
					</h3>
					<ul className="flex flex-col gap-2">
						{outgoing.map((edge: any) => (
							<li
								key={edge.id}
								className="flex items-center justify-between p-3 bg-white border border-slate-200 rounded-md shadow-sm hover:border-blue-300 transition-colors"
							>
								<span className="text-xs font-medium px-2 py-1 bg-slate-100 text-slate-600 rounded-full">
									{edge.relationship_type.replace(/_/g, " ")}
								</span>
								<Link
									to={`/projects/${projectId}/entities/${edge.target_entity_id}`}
									className="text-sm font-medium text-blue-600 hover:underline"
								>
									{edge.target_entity?.title || "Unknown Entity"}
								</Link>
							</li>
						))}
					</ul>
				</div>
			)}

			{/* Incoming (Source -> This entity) */}
			{incoming.length > 0 && (
				<div>
					<h3 className="text-sm font-semibold text-slate-900 mb-3 flex items-center gap-2">
						<ArrowLeft className="w-4 h-4 text-slate-400" />
						Incoming Relationships
					</h3>
					<ul className="flex flex-col gap-2">
						{incoming.map((edge: any) => (
							<li
								key={edge.id}
								className="flex items-center justify-between p-3 bg-white border border-slate-200 rounded-md shadow-sm hover:border-blue-300 transition-colors"
							>
								<Link
									to={`/projects/${projectId}/entities/${edge.source_entity_id}`}
									className="text-sm font-medium text-blue-600 hover:underline"
								>
									{edge.source_entity?.title || "Unknown Entity"}
								</Link>
								<span className="text-xs font-medium px-2 py-1 bg-slate-100 text-slate-600 rounded-full">
									{edge.relationship_type.replace(/_/g, " ")}
								</span>
							</li>
						))}
					</ul>
				</div>
			)}
		</div>
	);
}

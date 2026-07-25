import { Maximize, MousePointerClick, ZoomIn, ZoomOut } from "lucide-react";
import { useCallback, useMemo, useRef, useState } from "react";
import ForceGraph2D from "react-force-graph-2d";
import { useNavigate } from "react-router";
import { useEntityNeighbors } from "../hooks/useRelationships";

interface GraphPreviewProps {
	projectId: string;
	entityId: string; // The central entity
	height?: number;
}

export function GraphPreview({
	projectId,
	entityId,
	height = 400,
}: GraphPreviewProps) {
	const {
		data: neighborsData,
		isLoading,
		isError,
	} = useEntityNeighbors(projectId, entityId);
	const navigate = useNavigate();
	const fgRef = useRef<any>(null);

	const [hoverNode, setHoverNode] = useState<string | null>(null);

	// Compute graph data
	const graphData = useMemo(() => {
		const neighborhood = (neighborsData as any)?.data || neighborsData;
		if (!neighborhood || (!neighborhood.incoming && !neighborhood.outgoing))
			return { nodes: [], links: [] };

		const nodesMap = new Map<string, any>();
		const links: any[] = [];

		// Ensure central node exists
		nodesMap.set(entityId, {
			id: entityId,
			name: "Current Entity",
			val: 20,
			color: "#10b981",
		}); // Make current entity larger/green

		const addEdge = (edge: any, isIncoming: boolean) => {
			// Add source/target to nodes map if not exists
			const relatedId = isIncoming
				? edge.source_entity_id
				: edge.target_entity_id;
			const relatedEntity = isIncoming
				? edge.source_entity
				: edge.target_entity;

			if (!nodesMap.has(relatedId)) {
				nodesMap.set(relatedId, {
					id: relatedId,
					name: relatedEntity?.title || "Unknown Entity",
					type: relatedEntity?.type,
					val: 10,
					color: "#3b82f6", // Default blue
				});
			}

			links.push({
				source: edge.source_entity_id,
				target: edge.target_entity_id,
				label: edge.relationship_type,
				color: "#94a3b8",
			});
		};

		if (neighborhood.incoming) {
			neighborhood.incoming.forEach((edge: any) => {
				addEdge(edge, true);
			});
		}
		if (neighborhood.outgoing) {
			neighborhood.outgoing.forEach((edge: any) => {
				addEdge(edge, false);
			});
		}

		return {
			nodes: Array.from(nodesMap.values()),
			links,
		};
	}, [neighborsData, entityId]);

	const handleNodeClick = useCallback(
		(node: any) => {
			// Navigate to the clicked entity (assuming generic entity route)
			navigate(`/projects/${projectId}/entities/${node.id}`);
		},
		[navigate, projectId],
	);

	if (isLoading)
		return (
			<div className="animate-pulse h-full bg-slate-100 rounded-md flex items-center justify-center">
				Loading graph...
			</div>
		);
	if (isError)
		return <div className="text-red-500">Failed to load graph data.</div>;

	const handleZoomIn = useCallback(() => {
		if (fgRef.current) {
			const currentZoom = fgRef.current.zoom();
			fgRef.current.zoom(currentZoom * 1.5, 400);
		}
	}, []);

	const handleZoomOut = useCallback(() => {
		if (fgRef.current) {
			const currentZoom = fgRef.current.zoom();
			fgRef.current.zoom(currentZoom / 1.5, 400);
		}
	}, []);

	const handleFit = useCallback(() => {
		if (fgRef.current) {
			fgRef.current.zoomToFit(400, 50);
		}
	}, []);

	return (
		<div className="border border-slate-200 rounded-md overflow-hidden bg-white shadow-sm relative group">
			<div className="absolute top-2 right-2 z-10 flex flex-col gap-1 opacity-50 group-hover:opacity-100 transition-opacity duration-200">
				<button
					onClick={handleZoomIn}
					className="p-1.5 bg-white border border-slate-200 shadow-sm rounded hover:bg-slate-50 text-slate-600 transition-colors"
					title="Zoom In"
				>
					<ZoomIn size={16} />
				</button>
				<button
					onClick={handleZoomOut}
					className="p-1.5 bg-white border border-slate-200 shadow-sm rounded hover:bg-slate-50 text-slate-600 transition-colors"
					title="Zoom Out"
				>
					<ZoomOut size={16} />
				</button>
				<button
					onClick={handleFit}
					className="p-1.5 bg-white border border-slate-200 shadow-sm rounded hover:bg-slate-50 text-slate-600 transition-colors"
					title="Fit to Screen"
				>
					<Maximize size={16} />
				</button>
			</div>

			<ForceGraph2D
				ref={fgRef}
				graphData={graphData}
				width={undefined} // Auto-resize based on container
				height={height}
				nodeLabel="name"
				nodeColor={(node: any) =>
					node.id === hoverNode ? "#f59e0b" : node.color
				}
				nodeRelSize={6}
				linkDirectionalArrowLength={3.5}
				linkDirectionalArrowRelPos={1}
				linkCurvature={0.2}
				linkLabel="label"
				onNodeHover={(node: any) => setHoverNode(node?.id || null)}
				onNodeClick={handleNodeClick}
				cooldownTicks={100}
				onEngineStop={() => {
					if (fgRef.current) {
						fgRef.current.zoomToFit(400, 50);
					}
				}}
			/>
		</div>
	);
}

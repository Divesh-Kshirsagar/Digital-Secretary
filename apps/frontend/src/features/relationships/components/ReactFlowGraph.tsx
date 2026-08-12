import {
	Background,
	Controls,
	Handle,
	Position,
	ReactFlow,
	useEdgesState,
	useNodesState,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import dagre from "dagre";
import { useEffect } from "react";
import { useNavigate } from "react-router";
import { useEntityNeighbors } from "../hooks/useRelationships";

// Custom Node component
const EntityNode = ({ data }: any) => {
	const typeColor = data.isCenter
		? "bg-emerald-50 border-emerald-500 text-emerald-700"
		: "bg-white border-slate-300 text-slate-700";

	return (
		<div
			className={`px-4 py-2 shadow-sm rounded-md border-2 w-[200px] ${typeColor} cursor-pointer hover:shadow-md transition-shadow bg-white`}
			onClick={() => data.onClick(data.id)}
		>
			<Handle type="target" position={Position.Top} className="!bg-slate-400" />
			<div className="flex flex-col">
				<span className="text-[10px] uppercase font-bold text-slate-400 mb-1">
					{data.type}
				</span>
				<span className="text-sm font-semibold truncate" title={data.name}>
					{data.name}
				</span>
			</div>
			<Handle
				type="source"
				position={Position.Bottom}
				className="!bg-slate-400"
			/>
		</div>
	);
};

const nodeTypes = {
	entity: EntityNode,
};

const getLayoutedElements = (nodes: any[], edges: any[], direction = "TB") => {
	const dagreGraph = new dagre.graphlib.Graph();
	dagreGraph.setDefaultEdgeLabel(() => ({}));

	const nodeWidth = 220;
	const nodeHeight = 80;

	dagreGraph.setGraph({ rankdir: direction });

	nodes.forEach((node) => {
		dagreGraph.setNode(node.id, { width: nodeWidth, height: nodeHeight });
	});

	edges.forEach((edge) => {
		dagreGraph.setEdge(edge.source, edge.target);
	});

	dagre.layout(dagreGraph);

	const layoutedNodes = nodes.map((node) => {
		const nodeWithPosition = dagreGraph.node(node.id);
		return {
			...node,
			position: {
				x: nodeWithPosition.x - nodeWidth / 2,
				y: nodeWithPosition.y - nodeHeight / 2,
			},
		};
	});

	return { nodes: layoutedNodes, edges };
};

interface ReactFlowGraphProps {
	projectId: string;
	entityId: string;
}

export function ReactFlowGraph({ projectId, entityId }: ReactFlowGraphProps) {
	const {
		data: neighborsData,
		isLoading,
		isError,
	} = useEntityNeighbors(projectId, entityId);
	const navigate = useNavigate();

	const [nodes, setNodes, onNodesChange] = useNodesState([]);
	const [edges, setEdges, onEdgesChange] = useEdgesState([]);

	useEffect(() => {
		if (isLoading || isError) return;

		const neighborhood = (neighborsData as any)?.data || neighborsData;
		if (!neighborhood || (!neighborhood.incoming && !neighborhood.outgoing)) {
			setNodes([]);
			setEdges([]);
			return;
		}

		const nodesMap = new Map<string, any>();
		const initialEdges: any[] = [];

		const handleNodeClick = (clickedId: string) => {
			navigate(`/projects/${projectId}/entities/${clickedId}`);
		};

		// Add center node
		nodesMap.set(entityId, {
			id: entityId,
			type: "entity",
			data: {
				id: entityId,
				name: "Current Entity",
				type: "CURRENT",
				isCenter: true,
				onClick: handleNodeClick,
			},
			position: { x: 0, y: 0 },
		});

		const addEdge = (edge: any, isIncoming: boolean) => {
			const relatedId = isIncoming
				? edge.source_entity_id
				: edge.target_entity_id;
			const relatedEntity = isIncoming
				? edge.source_entity
				: edge.target_entity;

			if (!nodesMap.has(relatedId)) {
				nodesMap.set(relatedId, {
					id: relatedId,
					type: "entity",
					data: {
						id: relatedId,
						name: relatedEntity?.title || "Unknown Entity",
						type: relatedEntity?.type || "UNKNOWN",
						isCenter: false,
						onClick: handleNodeClick,
					},
					position: { x: 0, y: 0 },
				});
			}

			initialEdges.push({
				id: edge.id,
				source: edge.source_entity_id,
				target: edge.target_entity_id,
				label: edge.relationship_type.replace(/_/g, " "),
				animated: true,
				style: { stroke: "#94a3b8" },
				labelStyle: { fill: "#64748b", fontWeight: 500, fontSize: 10 },
				labelBgStyle: { fill: "#f8fafc" },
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

		const { nodes: layoutedNodes, edges: layoutedEdges } = getLayoutedElements(
			Array.from(nodesMap.values()),
			initialEdges,
		);

		setNodes(layoutedNodes as any);
		setEdges(layoutedEdges as any);
	}, [
		neighborsData,
		entityId,
		isLoading,
		isError,
		projectId,
		navigate,
		setNodes,
		setEdges,
	]);

	if (isLoading) {
		return (
			<div className="flex-1 w-full h-full bg-slate-50 flex items-center justify-center">
				<p className="text-slate-500 animate-pulse">Loading graph...</p>
			</div>
		);
	}

	if (isError) {
		return (
			<div className="flex-1 w-full h-full bg-slate-50 flex items-center justify-center">
				<p className="text-red-500">Failed to load graph data.</p>
			</div>
		);
	}

	return (
		<div className="flex-1 w-full h-full min-h-[500px]">
			<ReactFlow
				nodes={nodes}
				edges={edges}
				onNodesChange={onNodesChange}
				onEdgesChange={onEdgesChange}
				nodeTypes={nodeTypes}
				fitView
				attributionPosition="bottom-right"
			>
				<Background color="#cbd5e1" gap={16} />
				<Controls />
			</ReactFlow>
		</div>
	);
}

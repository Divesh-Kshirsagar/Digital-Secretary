import type {
	EntityResponse,
	SavedViewResponse,
} from "../../../client/types.gen";

interface BoardViewProps {
	entities: EntityResponse[];
	view: SavedViewResponse;
	onSelectEntity: (entityId: string) => void;
}

export function BoardView({ entities, view, onSelectEntity }: BoardViewProps) {
	// Parse view config
	let config: { groupBy?: string } = {};
	if (view.config) {
		try {
			config =
				typeof view.config === "string" ? JSON.parse(view.config) : view.config;
		} catch (e) {
			console.error("Failed to parse view config", e);
		}
	}
	const groupBy = config.groupBy || "status";

	// Determine columns dynamically based on the data
	const groups = Array.from(
		new Set(entities.map((e) => (e as any)[groupBy] || "None")),
	);

	const getEntitiesByGroup = (group: string) => {
		return entities.filter((e) => ((e as any)[groupBy] || "None") === group);
	};

	return (
		<div className="flex h-full gap-4 p-4 overflow-x-auto">
			{groups.map((group) => (
				<div
					key={group}
					className="flex flex-col w-80 shrink-0 bg-slate-50/50 rounded-lg border border-slate-200"
				>
					<div className="p-3 border-b border-slate-200 font-medium text-slate-700 flex items-center justify-between">
						{group}
						<span className="text-xs text-slate-400 bg-white px-2 py-0.5 rounded-full border border-slate-200">
							{getEntitiesByGroup(group).length}
						</span>
					</div>
					<div className="p-3 flex flex-col gap-3 overflow-y-auto">
						{getEntitiesByGroup(group).map((entity) => (
							<div
								key={entity.id}
								onClick={() => onSelectEntity(entity.id)}
								className="bg-white p-3 rounded shadow-sm border border-slate-200 cursor-pointer hover:border-blue-300 transition-colors"
							>
								<div className="font-medium text-slate-900 mb-1">
									{entity.title}
								</div>
								<div className="flex items-center justify-between mt-2">
									<span className="text-xs text-slate-500 capitalize">
										{entity.type}
									</span>
									{entity.priority && (
										<span className="text-xs font-medium px-1.5 py-0.5 bg-slate-100 text-slate-600 rounded">
											{entity.priority}
										</span>
									)}
								</div>
							</div>
						))}
					</div>
				</div>
			))}
		</div>
	);
}

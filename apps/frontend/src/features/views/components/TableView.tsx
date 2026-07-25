import { format } from "date-fns";
import type {
	EntityResponse,
	SavedViewResponse,
} from "../../../client/types.gen";

interface TableViewProps {
	entities: EntityResponse[];
	view: SavedViewResponse;
	onSelectEntity: (entityId: string) => void;
}

export function TableView({ entities, view, onSelectEntity }: TableViewProps) {
	// Parse view config for columns
	let config: { columns?: string[] } = {};
	if (view.config) {
		try {
			config =
				typeof view.config === "string" ? JSON.parse(view.config) : view.config;
		} catch (e) {
			console.error("Failed to parse view config", e);
		}
	}
	const columns = config.columns || [
		"title",
		"type",
		"status",
		"priority",
		"created_at",
	];

	if (!entities || entities.length === 0) {
		return (
			<div className="p-8 text-center text-slate-500">
				No items match this view.
			</div>
		);
	}

	return (
		<div className="w-full overflow-auto">
			<table className="w-full text-left text-sm whitespace-nowrap">
				<thead className="bg-slate-50 border-b border-slate-200">
					<tr>
						{columns.map((col) => (
							<th
								key={col}
								className="px-4 py-3 font-medium text-slate-600 capitalize"
							>
								{col.replace("_", " ")}
							</th>
						))}
					</tr>
				</thead>
				<tbody className="divide-y divide-slate-100 bg-white">
					{entities.map((entity) => (
						<tr
							key={entity.id}
							className="hover:bg-slate-50 cursor-pointer"
							onClick={() => onSelectEntity(entity.id)}
						>
							{columns.map((col) => {
								if (col === "title")
									return (
										<td
											key={col}
											className="px-4 py-3 font-medium text-slate-900"
										>
											{entity.title}
										</td>
									);
								if (col === "type")
									return (
										<td
											key={col}
											className="px-4 py-3 text-slate-500 capitalize"
										>
											{entity.type}
										</td>
									);
								if (col === "status")
									return (
										<td key={col} className="px-4 py-3">
											<span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-slate-100 text-slate-700">
												{entity.status}
											</span>
										</td>
									);
								if (col === "priority")
									return (
										<td key={col} className="px-4 py-3 text-slate-500">
											{entity.priority || "-"}
										</td>
									);
								if (col === "created_at")
									return (
										<td key={col} className="px-4 py-3 text-slate-500">
											{format(new Date(entity.created_at), "MMM d, yyyy")}
										</td>
									);
								return (
									<td key={col} className="px-4 py-3 text-slate-500">
										-
									</td>
								);
							})}
						</tr>
					))}
				</tbody>
			</table>
		</div>
	);
}

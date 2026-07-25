import type {
	EntityResponse,
	SavedViewResponse,
} from "../../../client/types.gen";
import { BoardView } from "./BoardView";
import { TableView } from "./TableView";

interface LayoutEngineProps {
	entities: EntityResponse[];
	view: SavedViewResponse | null;
	onSelectEntity: (entityId: string) => void;
}

export function LayoutEngine({
	entities,
	view,
	onSelectEntity,
}: LayoutEngineProps) {
	if (!view) {
		return (
			<div className="flex-1 p-8 text-center text-slate-500">
				Please select a view.
			</div>
		);
	}

	switch (view.layout_type) {
		case "TABLE":
			return (
				<TableView
					entities={entities}
					view={view}
					onSelectEntity={onSelectEntity}
				/>
			);
		case "BOARD":
			return (
				<BoardView
					entities={entities}
					view={view}
					onSelectEntity={onSelectEntity}
				/>
			);
		case "LIST":
			// Fallback to table for now
			return (
				<TableView
					entities={entities}
					view={view}
					onSelectEntity={onSelectEntity}
				/>
			);
		case "TIMELINE":
		case "CALENDAR":
		case "GRAPH":
			return (
				<div className="flex-1 p-8 text-center text-slate-500">
					{view.layout_type} layout is coming soon.
				</div>
			);
		default:
			return (
				<TableView
					entities={entities}
					view={view}
					onSelectEntity={onSelectEntity}
				/>
			);
	}
}

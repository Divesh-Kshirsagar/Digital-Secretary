import {
	Calendar,
	Columns3,
	LayoutGrid,
	List,
	Network,
	Table,
} from "lucide-react";
import type { SavedViewResponse } from "../../../client/types.gen";
import { cn } from "../../../lib/utils";

interface ViewHeaderProps {
	views: SavedViewResponse[];
	activeViewId: string | null;
	onViewChange: (viewId: string) => void;
}

export function ViewHeader({
	views,
	activeViewId,
	onViewChange,
}: ViewHeaderProps) {
	if (!views || views.length === 0) {
		return null;
	}

	const getLayoutIcon = (type: string) => {
		switch (type) {
			case "TABLE":
				return <Table size={14} />;
			case "BOARD":
				return <Columns3 size={14} />;
			case "LIST":
				return <List size={14} />;
			case "TIMELINE":
			case "CALENDAR":
				return <Calendar size={14} />;
			case "GRAPH":
				return <Network size={14} />;
			default:
				return <LayoutGrid size={14} />;
		}
	};

	return (
		<div className="flex items-center gap-2 border-b border-slate-200 bg-white px-4 py-2 overflow-x-auto no-scrollbar">
			{views.map((view) => {
				const isActive = view.id === activeViewId;
				return (
					<button
						key={view.id}
						onClick={() => onViewChange(view.id)}
						className={cn(
							"flex items-center gap-2 px-3 py-1.5 text-sm font-medium rounded-md transition-colors whitespace-nowrap",
							isActive
								? "bg-slate-100 text-slate-900"
								: "text-slate-500 hover:text-slate-800 hover:bg-slate-50",
						)}
					>
						<span
							className={cn("text-slate-400", isActive && "text-slate-700")}
						>
							{getLayoutIcon(view.layout_type || "TABLE")}
						</span>
						{view.name}
					</button>
				);
			})}
		</div>
	);
}

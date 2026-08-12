import { Network } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import {
	Sheet,
	SheetContent,
	SheetDescription,
	SheetHeader,
	SheetTitle,
	SheetTrigger,
} from "@/components/ui/sheet";
import { ReactFlowGraph } from "./ReactFlowGraph";

interface RelationshipGraphSidebarProps {
	projectId: string;
	entityId: string;
}

export function RelationshipGraphModal({
	projectId,
	entityId,
}: RelationshipGraphSidebarProps) {
	const [isOpen, setIsOpen] = useState(false);

	return (
		<Sheet open={isOpen} onOpenChange={setIsOpen}>
			<SheetTrigger>
				<Button variant="outline" className="w-full justify-start">
					<Network className="mr-2 size-4" />
					View Dependency Graph
				</Button>
			</SheetTrigger>
			<SheetContent
				side="right"
				className="w-full sm:max-w-4xl flex flex-col p-4"
			>
				<SheetHeader>
					<SheetTitle>Dependency Graph</SheetTitle>
					<SheetDescription>
						A visual representation of how this entity relates to others.
					</SheetDescription>
				</SheetHeader>
				<div className="flex-1 min-h-0 border rounded-md overflow-hidden mt-4">
					{isOpen && (
						<ReactFlowGraph projectId={projectId} entityId={entityId} />
					)}
				</div>
			</SheetContent>
		</Sheet>
	);
}

import { Network } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import {
	Dialog,
	DialogContent,
	DialogDescription,
	DialogHeader,
	DialogTitle,
	DialogTrigger,
} from "@/components/ui/dialog";
import { ReactFlowGraph } from "./ReactFlowGraph";

interface RelationshipGraphModalProps {
	projectId: string;
	entityId: string;
}

export function RelationshipGraphModal({
	projectId,
	entityId,
}: RelationshipGraphModalProps) {
	const [isOpen, setIsOpen] = useState(false);

	return (
		<Dialog open={isOpen} onOpenChange={setIsOpen}>
			<DialogTrigger asChild>
				<Button variant="outline" className="w-full justify-start">
					<Network className="mr-2 size-4" />
					View Dependency Graph
				</Button>
			</DialogTrigger>
			<DialogContent className="max-w-[90vw] w-[1200px] h-[85vh] max-h-[900px] flex flex-col">
				<DialogHeader>
					<DialogTitle>Dependency Graph</DialogTitle>
					<DialogDescription>
						A visual representation of how this entity relates to others.
					</DialogDescription>
				</DialogHeader>
				<div className="flex-1 min-h-0 border rounded-md overflow-hidden mt-4">
					{isOpen && (
						<ReactFlowGraph projectId={projectId} entityId={entityId} />
					)}
				</div>
			</DialogContent>
		</Dialog>
	);
}

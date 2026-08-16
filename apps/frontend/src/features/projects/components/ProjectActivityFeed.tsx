import { useQuery } from "@tanstack/react-query";
import { Clock, PlusCircle, CheckCircle, Trash2, Activity } from "lucide-react";
import { formatDistanceToNow } from "date-fns";
import { getActivityApiV1ProjectsProjectIdActivityGetOptions } from "@/client/@tanstack/react-query.gen";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Skeleton } from "@/components/ui/skeleton";

interface ProjectActivityFeedProps {
	projectId: string;
}

export function ProjectActivityFeed({ projectId }: ProjectActivityFeedProps) {
	const { data: response, isLoading } = useQuery({
		...getActivityApiV1ProjectsProjectIdActivityGetOptions({
			path: { project_id: projectId },
		}),
		refetchInterval: 15000,
	});

	if (isLoading) {
		return (
			<div className="space-y-3 p-4">
				{[1, 2, 3].map((i) => (
					<div key={i} className="flex items-center gap-3">
						<Skeleton className="h-6 w-6 rounded-full" />
						<div className="space-y-1 flex-1">
							<Skeleton className="h-4 w-3/4" />
							<Skeleton className="h-3 w-1/4" />
						</div>
					</div>
				))}
			</div>
		);
	}

	const activities = response?.activities || [];

	if (activities.length === 0) {
		return (
			<div className="flex flex-col items-center justify-center p-6 text-muted-foreground text-center">
				<Activity className="size-8 opacity-40 mb-2" />
				<p className="text-sm font-medium">No activity yet</p>
				<p className="text-xs">Changes to entities will appear here in real-time.</p>
			</div>
		);
	}

	const getActionIcon = (actionType: string) => {
		switch (actionType) {
			case "ENTITY_CREATED":
				return <PlusCircle className="size-4 text-blue-500 shrink-0" />;
			case "STATUS_CHANGED":
				return <CheckCircle className="size-4 text-green-500 shrink-0" />;
			case "ENTITY_DELETED":
				return <Trash2 className="size-4 text-red-500 shrink-0" />;
			default:
				return <Clock className="size-4 text-muted-foreground shrink-0" />;
		}
	};

	return (
		<ScrollArea className="h-full">
			<div className="divide-y divide-border/50">
				{activities.map((act) => (
					<div key={act.id} className="p-3 text-xs flex items-start gap-2.5 hover:bg-muted/30 transition-colors">
						<div className="mt-0.5">{getActionIcon(act.action_type)}</div>
						<div className="flex-1 min-w-0">
							<p className="font-medium text-foreground leading-tight truncate">
								{act.summary}
							</p>
							<p className="text-muted-foreground text-[11px] mt-0.5">
								{formatDistanceToNow(new Date(act.created_at), { addSuffix: true })}
							</p>
						</div>
					</div>
				))}
			</div>
		</ScrollArea>
	);
}

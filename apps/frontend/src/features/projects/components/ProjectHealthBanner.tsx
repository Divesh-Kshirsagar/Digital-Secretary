import { useQuery } from "@tanstack/react-query";
import { AlertTriangle, CheckCircle2, ShieldAlert } from "lucide-react";
import { getProjectHealthApiV1ProjectsProjectIdHealthGetOptions } from "@/client/@tanstack/react-query.gen";
import { Progress } from "@/components/ui/progress";

export function ProjectHealthBanner({ projectId }: { projectId: string }) {
	const { data: healthResponse, isLoading } = useQuery({
		...getProjectHealthApiV1ProjectsProjectIdHealthGetOptions({
			path: { project_id: projectId },
		}),
		refetchInterval: 30000, // Refresh every 30s
	});

	if (isLoading) {
		return (
			<div className="h-14 bg-muted/20 animate-pulse border-b flex items-center px-6" />
		);
	}

	const health = healthResponse;
	if (!health) return null;

	const isCritical = health.status === "CRITICAL";
	const isAtRisk = health.status === "AT_RISK";

	const getStatusColor = () => {
		if (isCritical) return "bg-red-50 border-red-200 text-red-900";
		if (isAtRisk) return "bg-amber-50 border-amber-200 text-amber-900";
		return "bg-green-50 border-green-200 text-green-900";
	};

	const getStatusIcon = () => {
		if (isCritical) return <ShieldAlert className="size-5 text-red-600" />;
		if (isAtRisk) return <AlertTriangle className="size-5 text-amber-600" />;
		return <CheckCircle2 className="size-5 text-green-600" />;
	};

	return (
		<div className={`flex items-center justify-between px-6 py-3 border-b text-sm ${getStatusColor()}`}>
			<div className="flex items-center gap-3">
				{getStatusIcon()}
				<div>
					<span className="font-semibold">
						{health.status === "ON_TRACK"
							? "On Track"
							: health.status === "AT_RISK"
								? "At Risk"
								: "Critical"}
					</span>
					<span className="mx-2 opacity-50">•</span>
					<span>Health Score: {health.health_score}</span>
					<span className="mx-2 opacity-50">•</span>
					<span>Risk Score: {health.risk_score}</span>
				</div>
			</div>
			
			<div className="flex items-center gap-6">
				<div className="flex gap-4 opacity-80 text-xs">
					<span title="Overdue Entities">
						{health.overdue_entities} overdue
					</span>
					<span title="Blocked Entities">
						{health.blocked_entities} blocked
					</span>
					<span title="Unowned Entities">
						{health.unowned_entities} unowned
					</span>
				</div>
				<div className="flex items-center gap-2 min-w-[150px]">
					<span className="text-xs font-medium w-10 text-right">
						{Math.round(health.completion_percentage)}%
					</span>
					<Progress 
						value={health.completion_percentage} 
						className="h-2 flex-1" 
					/>
				</div>
			</div>
		</div>
	);
}

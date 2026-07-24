import type { FallbackProps } from "react-error-boundary";
import { Button } from "@/components/ui/button";

export function ErrorFallback({ error, resetErrorBoundary }: FallbackProps) {
	return (
		<div className="flex flex-col items-center justify-center min-h-screen p-4 text-center">
			<h1 className="text-4xl font-bold mb-4">Something went wrong</h1>
			<p className="text-muted-foreground mb-6 max-w-md">
				An unexpected error occurred. You can try refreshing the page, or return
				to the dashboard.
			</p>
			<div className="text-sm bg-muted p-4 rounded-md mb-6 max-w-full overflow-auto text-left text-destructive">
				{(error as Error).message}
			</div>
			<div className="flex gap-4">
				<Button onClick={resetErrorBoundary}>Try again</Button>
				<Button variant="outline" onClick={() => (window.location.href = "/")}>
					Go to Dashboard
				</Button>
			</div>
		</div>
	);
}

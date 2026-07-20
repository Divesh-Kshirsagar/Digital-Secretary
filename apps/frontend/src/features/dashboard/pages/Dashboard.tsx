export default function Dashboard() {
  return (
    <div className="flex-1 p-8 overflow-auto">
      <div className="max-w-5xl mx-auto space-y-8">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-foreground">Dashboard</h1>
          <p className="text-sm text-muted-foreground mt-1">Overview of your active projects and tasks.</p>
        </div>
        
        {/* Empty State / List Area placeholder */}
        <div className="border border-border rounded-lg border-dashed p-12 flex flex-col items-center justify-center text-center">
          <h3 className="text-base font-medium text-foreground mb-1">Welcome to Digital Secretary!</h3>
          <p className="text-sm text-muted-foreground max-w-sm">
            Your workspace is ready. More features coming soon.
          </p>
        </div>
      </div>
    </div>
  );
}

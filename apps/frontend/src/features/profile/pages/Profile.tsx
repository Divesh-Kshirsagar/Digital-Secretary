import { useAuth } from "@/features/auth/hooks/useAuth";
import { Button } from "@/components/ui/button";

export default function Profile() {
  const { user, logout } = useAuth();

  return (
    <div className="flex-1 p-8 overflow-auto">
      <div className="max-w-2xl mx-auto space-y-8">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-foreground">Profile</h1>
          <p className="text-sm text-muted-foreground mt-1">Manage your account settings and preferences.</p>
        </div>

        <div className="bg-card rounded-lg border border-border p-6 space-y-4">
          <div className="space-y-1">
            <h3 className="text-lg font-medium text-foreground">Account Information</h3>
            <p className="text-sm text-muted-foreground">Your personal details.</p>
          </div>

          <div className="space-y-4 pt-4">
            <div className="grid grid-cols-3 items-center gap-4 border-b border-border pb-4">
              <span className="text-sm font-medium text-foreground">Name</span>
              <span className="col-span-2 text-sm text-muted-foreground">{user?.name}</span>
            </div>
            <div className="grid grid-cols-3 items-center gap-4 border-b border-border pb-4">
              <span className="text-sm font-medium text-foreground">Email</span>
              <span className="col-span-2 text-sm text-muted-foreground">{user?.email}</span>
            </div>
            <div className="grid grid-cols-3 items-center gap-4">
              <span className="text-sm font-medium text-foreground">Status</span>
              <span className="col-span-2 text-sm text-muted-foreground capitalize">{user?.status?.toLowerCase()}</span>
            </div>
          </div>
          
          <div className="pt-6">
            <Button variant="destructive" onClick={logout}>Log out</Button>
          </div>
        </div>
      </div>
    </div>
  );
}

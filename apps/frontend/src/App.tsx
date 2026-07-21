import { TooltipProvider } from "@/components/ui/tooltip";
import { SidebarProvider, Sidebar, SidebarHeader, SidebarContent, SidebarGroup, SidebarGroupContent, SidebarGroupLabel, SidebarMenu, SidebarMenuItem, SidebarMenuButton, SidebarFooter } from "@/components/ui/sidebar";
import { LayoutDashboard, Users, Settings, Search, Menu, LogOut, CreditCard, FolderOpen } from "lucide-react";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Link, Outlet } from "react-router";
import { useAuth } from "@/features/auth/hooks/useAuth";
import { ThemeToggle } from "@/components/ThemeToggle";
import { OrganizationSwitcher } from "@/features/organizations/components/OrganizationSwitcher";
import { useOrgStore } from "@/features/organizations/store/orgStore";


export default function App() {
  const { user, logout } = useAuth();
  const activeOrgId = useOrgStore((s) => s.activeOrgId);
  
  // Create a nice fallback from the user's name
  const initials = user?.name ? user.name.split(" ").map(n => n[0]).join("").substring(0, 2).toUpperCase() : "DS";


  return (
    <TooltipProvider>
      <SidebarProvider>
        <div className="flex min-h-screen w-full bg-background text-foreground">
          {/* Main Sidebar */}
          <Sidebar className="border-r border-border bg-sidebar" variant="inset">
            <SidebarHeader className="h-14 flex flex-row items-center justify-between border-b border-border px-4">
              <div className="flex items-center gap-3">
                <img src="/logo.svg" alt="Digital Secretary Logo" className="size-6" />
                <span className="font-semibold text-sm tracking-tight text-foreground">Secretary</span>
              </div>
              <Button variant="ghost" size="icon" className="size-8 text-muted-foreground hover:text-foreground">
                <Menu className="size-4" />
              </Button>
            </SidebarHeader>

            <SidebarContent>
              {/* Organization switcher */}
              <div className="px-2 py-2 border-b border-border">
                <OrganizationSwitcher />
              </div>

              <SidebarGroup>
                <SidebarGroupLabel className="text-xs font-medium tracking-wide text-muted-foreground mt-2">Workspace</SidebarGroupLabel>

                <SidebarGroupContent>
                  <SidebarMenu>
                    <SidebarMenuItem>
                      <SidebarMenuButton tooltip="Projects" render={<Link to="/projects" />}>
                        <FolderOpen className="size-4" />
                        <span>Projects</span>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                    <SidebarMenuItem>
                      <SidebarMenuButton tooltip="Dashboard" render={<Link to="/dashboard" />}>
                        <LayoutDashboard className="size-4" />
                        <span>Dashboard</span>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                    <SidebarMenuItem>
                      <SidebarMenuButton tooltip="Team" render={<Link to={activeOrgId ? `/organizations/${activeOrgId}/members` : "/organizations/new"} />}>
                        <Users className="size-4" />
                        <span>Team</span>
                      </SidebarMenuButton>
                    </SidebarMenuItem>

                  </SidebarMenu>
                </SidebarGroupContent>
              </SidebarGroup>
              
              <SidebarGroup>
                <SidebarGroupLabel className="text-xs font-medium tracking-wide text-muted-foreground mt-4">Settings</SidebarGroupLabel>
                <SidebarGroupContent>
                  <SidebarMenu>
                    <SidebarMenuItem>
                      <SidebarMenuButton tooltip="Configuration">
                        <Settings className="size-4" />
                        <span>Configuration</span>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                    <SidebarMenuItem>
                      <SidebarMenuButton tooltip="Billing" render={<Link to="/settings/billing" />}>
                        <CreditCard className="size-4" />
                        <span>Billing</span>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                  </SidebarMenu>
                </SidebarGroupContent>
              </SidebarGroup>
            </SidebarContent>
            
            <SidebarFooter className="border-t border-border p-4">
              <Button variant="ghost" className="w-full justify-start text-muted-foreground hover:text-foreground hover:bg-muted" onClick={logout}>
                <LogOut className="size-4 mr-2" />
                Log out
              </Button>
            </SidebarFooter>
          </Sidebar>

          {/* Main Content Area */}
          <main className="flex-1 flex flex-col min-w-0 bg-background">
            {/* Top Navigation Bar */}
            <header className="h-14 flex items-center justify-between px-6 border-b border-border sticky top-0 bg-background z-header">
              <div className="flex items-center gap-4 flex-1">
                <div className="relative w-full max-w-sm hidden md:block">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-muted-foreground" />
                  <Input 
                    type="search" 
                    placeholder="Search..." 
                    className="w-full pl-9 bg-background border-border shadow-none h-8 text-sm transition-colors focus-visible:border-ring rounded-md"
                  />
                </div>
              </div>
              
              <div className="flex items-center gap-4">
                <ThemeToggle />
                <Link to="/profile">
                  <Avatar className="size-8 cursor-pointer border border-border transition-opacity hover:opacity-80">
                    <AvatarImage src={user?.avatar_url || ""} />
                    <AvatarFallback className="bg-muted text-foreground text-xs font-medium">{initials}</AvatarFallback>
                  </Avatar>
                </Link>
              </div>
            </header>

            {/* Render matched child route (Dashboard or Profile) */}
            <Outlet />
          </main>
        </div>
      </SidebarProvider>
    </TooltipProvider>
  );
}

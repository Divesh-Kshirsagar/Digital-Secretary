import { TooltipProvider } from "@/components/ui/tooltip";
import { SidebarProvider, Sidebar, SidebarHeader, SidebarContent, SidebarGroup, SidebarGroupContent, SidebarGroupLabel, SidebarMenu, SidebarMenuItem, SidebarMenuButton } from "@/components/ui/sidebar";
import { LayoutDashboard, Users, Settings, Search, Menu, Plus } from "lucide-react";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

export default function App() {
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
              <SidebarGroup>
                <SidebarGroupLabel className="text-xs font-medium tracking-wide text-muted-foreground mt-2">Workspace</SidebarGroupLabel>
                <SidebarGroupContent>
                  <SidebarMenu>
                    <SidebarMenuItem>
                      <SidebarMenuButton isActive tooltip="Dashboard">
                        <LayoutDashboard className="size-4" />
                        <span>Dashboard</span>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                    <SidebarMenuItem>
                      <SidebarMenuButton tooltip="Team">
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
                  </SidebarMenu>
                </SidebarGroupContent>
              </SidebarGroup>
            </SidebarContent>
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
                <Button size="sm" className="h-8 gap-2">
                  <Plus className="size-3.5" />
                  <span>New Project</span>
                </Button>
                <Avatar className="size-8 cursor-pointer">
                  <AvatarImage src="https://github.com/shadcn.png" />
                  <AvatarFallback className="bg-muted text-muted-foreground text-xs">DS</AvatarFallback>
                </Avatar>
              </div>
            </header>

            {/* Dashboard Content */}
            <div className="flex-1 p-8 overflow-auto">
              <div className="max-w-5xl mx-auto space-y-8">
                <div>
                  <h1 className="text-2xl font-semibold tracking-tight text-foreground">Dashboard</h1>
                  <p className="text-sm text-muted-foreground mt-1">Overview of your active projects and tasks.</p>
                </div>
                
                {/* Minimal Stat Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-card rounded-lg border border-border p-5 flex flex-col gap-1">
                    <span className="text-sm font-medium text-muted-foreground">Active Projects</span>
                    <span className="text-3xl font-semibold text-foreground">12</span>
                  </div>
                  <div className="bg-card rounded-lg border border-border p-5 flex flex-col gap-1">
                    <span className="text-sm font-medium text-muted-foreground">Pending Tasks</span>
                    <span className="text-3xl font-semibold text-foreground">34</span>
                  </div>
                  <div className="bg-card rounded-lg border border-border p-5 flex flex-col gap-1">
                    <span className="text-sm font-medium text-muted-foreground">Team Members</span>
                    <span className="text-3xl font-semibold text-foreground">8</span>
                  </div>
                </div>
                
                {/* Empty State / List Area placeholder */}
                <div className="border border-border rounded-lg border-dashed p-12 flex flex-col items-center justify-center text-center">
                  <div className="size-10 rounded-full bg-muted flex items-center justify-center mb-4">
                    <LayoutDashboard className="size-5 text-muted-foreground" />
                  </div>
                  <h3 className="text-base font-medium text-foreground mb-1">No recent activity</h3>
                  <p className="text-sm text-muted-foreground mb-4 max-w-sm">Projects and tasks you interact with will appear here. Get started by creating a new project.</p>
                  <Button variant="outline" size="sm" className="h-8">Create Project</Button>
                </div>
              </div>
            </div>
          </main>
        </div>
      </SidebarProvider>
    </TooltipProvider>
  );
}

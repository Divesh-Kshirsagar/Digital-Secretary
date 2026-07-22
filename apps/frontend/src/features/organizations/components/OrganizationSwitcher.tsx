import { useState } from "react";
import { Building2, ChevronDown, Plus, Settings } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { useMyOrganizations } from "../hooks/useOrganization";
import { useOrgStore } from "../store/orgStore";
import { useNavigate } from "react-router";

export function OrganizationSwitcher() {
  const { data: orgs = [], isLoading } = useMyOrganizations();
  const { activeOrgId, setActiveOrgId } = useOrgStore();
  const navigate = useNavigate();

  const activeOrg = orgs.find((o) => o.id === activeOrgId) ?? orgs[0] ?? null;

  // Auto-select first org if none active
  if (!activeOrgId && orgs.length > 0 && orgs[0]) {
    setActiveOrgId(orgs[0].id);
  }

  if (isLoading) {
    return (
      <div className="flex items-center gap-2 px-3 py-2 text-sm text-muted-foreground">
        <Building2 className="h-4 w-4 animate-pulse" />
        <span>Loading...</span>
      </div>
    );
  }

  if (!activeOrg) {
    return (
      <button
        className="flex w-full items-center gap-2 rounded-md px-3 py-2 text-sm text-muted-foreground hover:bg-accent/50 transition-colors"
        onClick={() => navigate("/organizations/new")}
      >
        <Plus className="h-4 w-4" />
        <span>Create Organization</span>
      </button>
    );
  }

  return (
    <DropdownMenu>
      {/* Base UI Trigger renders its own <button> — do NOT wrap in <Button> */}
      <DropdownMenuTrigger
        className="flex w-full items-center justify-between gap-2 rounded-md px-2 py-1.5 text-sm font-medium hover:bg-accent/50 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
      >
        <div className="flex items-center gap-2 min-w-0">
          <div className="flex h-6 w-6 shrink-0 items-center justify-center rounded bg-primary text-xs font-bold text-primary-foreground">
            {activeOrg.name[0]?.toUpperCase()}
          </div>
          <span className="truncate text-sm">{activeOrg.name}</span>
        </div>
        <ChevronDown className="h-3.5 w-3.5 shrink-0 text-muted-foreground" />
      </DropdownMenuTrigger>

      <DropdownMenuContent className="w-56" align="start">
        {/* Label MUST be inside a Group for Base UI context */}
        <DropdownMenuGroup>
          <DropdownMenuLabel className="text-xs text-muted-foreground">Organizations</DropdownMenuLabel>
          {orgs.map((org) => (
            <DropdownMenuItem
              key={org.id}
              className="flex items-center gap-2 cursor-pointer"
              onClick={() => setActiveOrgId(org.id)}
            >
              <div className="flex h-5 w-5 shrink-0 items-center justify-center rounded bg-muted text-xs font-bold">
                {org.name[0]?.toUpperCase()}
              </div>
              <span className="truncate">{org.name}</span>
              {org.id === activeOrgId && (
                <span className="ml-auto text-xs text-primary">✓</span>
              )}
            </DropdownMenuItem>
          ))}
        </DropdownMenuGroup>

        <DropdownMenuSeparator />

        <DropdownMenuGroup>
          <DropdownMenuItem
            className="flex items-center gap-2 cursor-pointer text-muted-foreground"
            onClick={() => navigate(`/organizations/${activeOrg.id}/settings`)}
          >
            <Settings className="h-4 w-4" />
            <span>Settings</span>
          </DropdownMenuItem>

          <DropdownMenuItem
            className="flex items-center gap-2 cursor-pointer text-muted-foreground"
            onClick={() => navigate("/organizations/new")}
          >
            <Plus className="h-4 w-4" />
            <span>New Organization</span>
          </DropdownMenuItem>
        </DropdownMenuGroup>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

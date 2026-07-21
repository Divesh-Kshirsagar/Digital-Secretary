import { useState } from "react";
import { Building2, ChevronDown, Plus, Settings } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Button } from "@/components/ui/button";
import { useMyOrganizations } from "../hooks/useOrganization";
import { useOrgStore } from "../store/orgStore";
import { useNavigate } from "react-router-dom";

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
      <Button
        variant="ghost"
        size="sm"
        className="w-full justify-start gap-2 text-muted-foreground"
        onClick={() => navigate("/organizations/new")}
      >
        <Plus className="h-4 w-4" />
        <span>Create Organization</span>
      </Button>
    );
  }

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button
          variant="ghost"
          size="sm"
          className="w-full justify-between gap-2 font-medium hover:bg-accent/50"
        >
          <div className="flex items-center gap-2 min-w-0">
            <div className="flex h-6 w-6 shrink-0 items-center justify-center rounded bg-primary text-xs font-bold text-primary-foreground">
              {activeOrg.name[0]?.toUpperCase()}
            </div>
            <span className="truncate text-sm">{activeOrg.name}</span>
          </div>
          <ChevronDown className="h-3.5 w-3.5 shrink-0 text-muted-foreground" />
        </Button>
      </DropdownMenuTrigger>

      <DropdownMenuContent className="w-56" align="start">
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

        <DropdownMenuSeparator />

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
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

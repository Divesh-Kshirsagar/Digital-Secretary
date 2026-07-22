import { Shield, MoreHorizontal, UserMinus, User } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Badge } from "@/components/ui/badge";
import {
  useOrganizationMembers,
  useRemoveMember,
  useUpdateMemberRole,
} from "../hooks/useOrganization";
import type { OrgMemberRole } from "../api/organizations";

const ROLE_COLORS: Record<OrgMemberRole, string> = {
  owner: "bg-amber-500/15 text-amber-600 border-amber-500/30",
  admin: "bg-blue-500/15 text-blue-600 border-blue-500/30",
  member: "bg-muted text-muted-foreground",
};

interface MemberListProps {
  orgId: string;
  /** The currently authenticated user's ID — used to label "(you)" */
  currentUserId?: string;
  /** The current user's role in this org — gates manage actions */
  currentUserRole?: OrgMemberRole;
}

export function MemberList({ orgId, currentUserId, currentUserRole }: MemberListProps) {
  const { data: members = [], isLoading } = useOrganizationMembers(orgId);
  const removeMember = useRemoveMember(orgId);
  const updateRole = useUpdateMemberRole(orgId);

  const canManage = currentUserRole === "owner" || currentUserRole === "admin";

  if (isLoading) {
    return (
      <div className="space-y-2">
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-14 rounded-lg bg-muted/40 animate-pulse" />
        ))}
      </div>
    );
  }

  if (members.length === 0) {
    return (
      <div className="flex items-center justify-center py-8 text-sm text-muted-foreground">
        No members found.
      </div>
    );
  }

  return (
    <div className="space-y-1">
      {members.map((member) => {
        const isYou = member.user_id === currentUserId;
        // Short display until user profiles are available (Phase 11)
        const displayId = member.user_id.slice(0, 8) + "…";

        return (
          <div
            key={member.id}
            className="flex items-center justify-between rounded-lg px-3 py-2.5 hover:bg-accent/40 transition-colors"
          >
            <div className="flex items-center gap-3">
              {/* Avatar placeholder */}
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-sm font-semibold text-primary shrink-0">
                <User className="h-4 w-4" />
              </div>
              <div>
                <div className="flex items-center gap-1.5">
                  <p className="text-sm font-medium leading-none font-mono">{displayId}</p>
                  {isYou && (
                    <span className="text-xs text-muted-foreground bg-muted rounded-full px-1.5 py-px">
                      you
                    </span>
                  )}
                </div>
                <p className="text-xs text-muted-foreground mt-0.5">
                  Joined {new Date(member.created_at).toLocaleDateString()}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2">
              <Badge
                variant="outline"
                className={`text-xs capitalize ${ROLE_COLORS[member.role]}`}
              >
                {member.role === "owner" && <Shield className="h-3 w-3 mr-1" />}
                {member.role}
              </Badge>

              {/* Only show actions if: current user can manage AND target is not self AND target is not owner */}
              {canManage && !isYou && member.role !== "owner" && (
                <DropdownMenu>
                  {/* Base UI renders its own <button> — no asChild wrapper */}
                  <DropdownMenuTrigger
                    className="flex h-7 w-7 items-center justify-center rounded-md hover:bg-accent transition-colors focus-visible:outline-none"
                  >
                    <MoreHorizontal className="h-4 w-4" />
                  </DropdownMenuTrigger>
                  <DropdownMenuContent align="end">
                    {currentUserRole === "owner" && member.role !== "admin" && (
                      <DropdownMenuItem
                        onClick={() =>
                          updateRole.mutate({ userId: member.user_id, role: "admin" })
                        }
                      >
                        Make Admin
                      </DropdownMenuItem>
                    )}
                    {currentUserRole === "owner" && member.role === "admin" && (
                      <DropdownMenuItem
                        onClick={() =>
                          updateRole.mutate({ userId: member.user_id, role: "member" })
                        }
                      >
                        Demote to Member
                      </DropdownMenuItem>
                    )}
                    <DropdownMenuItem
                      className="text-destructive focus:text-destructive"
                      onClick={() => removeMember.mutate(member.user_id)}
                    >
                      <UserMinus className="h-4 w-4 mr-2" />
                      Remove
                    </DropdownMenuItem>
                  </DropdownMenuContent>
                </DropdownMenu>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}

import { useState } from "react";
import { useParams } from "react-router";
import { UserPlus, Mail, Clock } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { MemberList } from "../components/MemberList";
import { InviteModal } from "../components/InviteModal";
import { useOrganization, useOrganizationInvites, useOrganizationMembers } from "../hooks/useOrganization";
import { useAuth } from "@/features/auth/hooks/useAuth";

export function MemberManagement() {
  const { orgId = "" } = useParams<{ orgId: string }>();
  const [inviteOpen, setInviteOpen] = useState(false);
  const { user } = useAuth();

  const { data: org } = useOrganization(orgId);
  const { data: members = [] } = useOrganizationMembers(orgId);
  const { data: invites = [] } = useOrganizationInvites(orgId);

  // Derive current user's role in this org from the members list
  const currentUserMembership = members.find((m) => m.user_id === user?.id);
  const currentUserRole = currentUserMembership?.role;
  const canInvite = currentUserRole === "owner" || currentUserRole === "admin";

  const pendingInvites = invites.filter((i) => i.status === "pending");

  return (
    <div className="max-w-2xl mx-auto py-8 px-4 space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold">Members</h1>
          <p className="text-sm text-muted-foreground mt-0.5">
            Manage who has access to <span className="font-medium">{org?.name}</span>
          </p>
        </div>
        {canInvite && (
          <Button onClick={() => setInviteOpen(true)}>
            <UserPlus className="h-4 w-4 mr-2" />
            Invite
          </Button>
        )}
      </div>

      {/* Active members — passes currentUserId so (you) label works */}
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-medium text-muted-foreground uppercase tracking-wider">
            Active Members
          </h2>
          <span className="text-xs text-muted-foreground">{members.length} member{members.length !== 1 ? "s" : ""}</span>
        </div>
        <div className="rounded-xl border bg-card overflow-hidden">
          <MemberList
            orgId={orgId}
            currentUserId={user?.id}
            currentUserRole={currentUserRole}
          />
        </div>
      </section>

      {/* Pending invites — always shown to admins/owners, even if count is 0 */}
      {canInvite && (
        <section className="space-y-3">
          <div className="flex items-center gap-2">
            <h2 className="text-sm font-medium text-muted-foreground uppercase tracking-wider">
              Pending Invitations
            </h2>
            {pendingInvites.length > 0 && (
              <Badge variant="secondary" className="text-xs">{pendingInvites.length}</Badge>
            )}
          </div>

          {pendingInvites.length === 0 ? (
            <div className="flex items-center gap-2 text-sm text-muted-foreground py-3">
              <Clock className="h-4 w-4 opacity-50" />
              <span>No pending invitations</span>
            </div>
          ) : (
            <div className="rounded-xl border bg-card divide-y overflow-hidden">
              {pendingInvites.map((invite) => (
                <div
                  key={invite.id}
                  className="flex items-center justify-between px-4 py-3"
                >
                  <div className="flex items-center gap-3">
                    <div className="flex h-8 w-8 items-center justify-center rounded-full bg-muted shrink-0">
                      <Mail className="h-4 w-4 text-muted-foreground" />
                    </div>
                    <div>
                      <p className="text-sm font-medium">{invite.email}</p>
                      <p className="text-xs text-muted-foreground">
                        Invited {new Date(invite.created_at).toLocaleDateString()} · awaiting acceptance
                      </p>
                    </div>
                  </div>
                  <Badge variant="outline" className="text-xs capitalize shrink-0">
                    {invite.role}
                  </Badge>
                </div>
              ))}
            </div>
          )}
        </section>
      )}

      <InviteModal orgId={orgId} open={inviteOpen} onClose={() => setInviteOpen(false)} />
    </div>
  );
}

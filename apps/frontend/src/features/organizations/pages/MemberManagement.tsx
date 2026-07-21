import { useState } from "react";
import { useParams } from "react-router-dom";
import { UserPlus, Mail } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { MemberList } from "../components/MemberList";
import { InviteModal } from "../components/InviteModal";
import { useOrganization, useOrganizationInvites } from "../hooks/useOrganization";

export function MemberManagement() {
  const { orgId = "" } = useParams<{ orgId: string }>();
  const [inviteOpen, setInviteOpen] = useState(false);
  const { data: org } = useOrganization(orgId);
  const { data: invites = [] } = useOrganizationInvites(orgId);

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
        <Button onClick={() => setInviteOpen(true)}>
          <UserPlus className="h-4 w-4 mr-2" />
          Invite
        </Button>
      </div>

      {/* Active members */}
      <section className="space-y-3">
        <h2 className="text-sm font-medium text-muted-foreground uppercase tracking-wider">
          Active Members
        </h2>
        <MemberList orgId={orgId} />
      </section>

      {/* Pending invites */}
      {pendingInvites.length > 0 && (
        <section className="space-y-3">
          <h2 className="text-sm font-medium text-muted-foreground uppercase tracking-wider flex items-center gap-2">
            Pending Invitations
            <Badge variant="secondary" className="text-xs">{pendingInvites.length}</Badge>
          </h2>
          <div className="space-y-1">
            {pendingInvites.map((invite) => (
              <div
                key={invite.id}
                className="flex items-center justify-between rounded-lg px-3 py-2.5 bg-muted/30 border border-dashed"
              >
                <div className="flex items-center gap-3">
                  <div className="flex h-8 w-8 items-center justify-center rounded-full bg-muted">
                    <Mail className="h-4 w-4 text-muted-foreground" />
                  </div>
                  <div>
                    <p className="text-sm font-medium">{invite.email}</p>
                    <p className="text-xs text-muted-foreground">Invitation pending</p>
                  </div>
                </div>
                <Badge variant="outline" className="text-xs capitalize">
                  {invite.role}
                </Badge>
              </div>
            ))}
          </div>
        </section>
      )}

      <InviteModal orgId={orgId} open={inviteOpen} onClose={() => setInviteOpen(false)} />
    </div>
  );
}

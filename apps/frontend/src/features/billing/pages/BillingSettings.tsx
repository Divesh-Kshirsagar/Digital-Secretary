import { useBilling } from "../hooks/useBilling";
import { getPlans, getMyUpgradeRequest, submitUpgradeRequest } from "../api";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { CheckCircle2, Building, CreditCard, Clock, XCircle } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { useEffect } from "react";

export default function BillingSettings() {
  const { subscription, isLoading: billingLoading } = useBilling();
  const queryClient = useQueryClient();

  const { data: plans = [], isLoading: plansLoading } = useQuery({
    queryKey: ["plans"],
    queryFn: async () => {
      const res = await getPlans();
      return res || [];
    },
  });

  const { data: upgradeRequest, isLoading: upgradeLoading } = useQuery({
    queryKey: ["upgrade-request"],
    queryFn: getMyUpgradeRequest,
    staleTime: 0,
    refetchOnWindowFocus: true,
  });

  const upgradeMutation = useMutation({
    mutationFn: ({ planId, note }: { planId: string; note?: string }) =>
      submitUpgradeRequest(planId, note),
    onSuccess: () => {
      // Invalidate all billing data so everything re-fetches fresh
      queryClient.invalidateQueries({ queryKey: ["upgrade-request"] });
      queryClient.invalidateQueries({ queryKey: ["subscription"] });
      queryClient.invalidateQueries({ queryKey: ["entitlements"] });
    },
  });

  const pendingRequest = upgradeRequest?.status === "PENDING" ? upgradeRequest : null;
  const approvedRequest = upgradeRequest?.status === "APPROVED" ? upgradeRequest : null;
  const rejectedRequest = upgradeRequest?.status === "REJECTED" ? upgradeRequest : null;

  // When we detect an approved request, immediately refetch the subscription
  // so the current plan card reflects the upgraded plan.
  useEffect(() => {
    if (approvedRequest) {
      queryClient.invalidateQueries({ queryKey: ["subscription"] });
      queryClient.invalidateQueries({ queryKey: ["entitlements"] });
    }
  }, [approvedRequest?.id, queryClient]);

  if (billingLoading || plansLoading || upgradeLoading) {
    return (
      <div className="p-8 text-center text-muted-foreground animate-pulse">
        Loading billing settings...
      </div>
    );
  }

  // Derive the effective current plan:
  // If the subscription has already been updated (plan_id matches approved request),
  // use that. Otherwise fall back to the approved request's plan so the card
  // is never stale even if the subscription cache hasn't caught up yet.
  const subscriptionPlan = subscription?.plan || null;
  const approvedPlan = approvedRequest?.requested_plan || null;
  const currentPlan =
    approvedPlan && subscriptionPlan?.id !== approvedPlan.id
      ? approvedPlan          // subscription cache is stale — show approved plan
      : subscriptionPlan;     // subscription is up-to-date
  const currentStatus = subscription?.status ?? null;

  return (
    <div className="max-w-5xl mx-auto p-6 md:p-10 space-y-10 animate-in fade-in slide-in-from-bottom-4 duration-500 w-full">
      <div>
        <h1 className="text-3xl font-bold tracking-tight mb-2">Billing &amp; Plans</h1>
        <p className="text-muted-foreground">
          Manage your subscription and billing preferences.
        </p>
      </div>

      {/* Current plan card */}
      <div className="bg-card border border-border rounded-xl overflow-hidden shadow-sm">
        <div className="p-6 md:p-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="flex items-center gap-4">
            <div className="size-16 rounded-full bg-primary/10 flex items-center justify-center shrink-0">
              <Building className="size-8 text-primary" />
            </div>
            <div>
              <p className="text-sm font-medium text-muted-foreground mb-1">Current Plan</p>
              <div className="flex items-center gap-3">
                <h2 className="text-2xl font-bold">{currentPlan?.name || "No Active Plan"}</h2>
                {subscription?.status === "ACTIVE" && (
                  <Badge variant="default" className="bg-green-500/10 text-green-600 hover:bg-green-500/20 border-green-500/20">Active</Badge>
                )}
                {subscription?.status === "TRIALING" && (
                  <Badge variant="secondary" className="bg-blue-500/10 text-blue-600 hover:bg-blue-500/20 border-blue-500/20">Trialing</Badge>
                )}
              </div>
            </div>
          </div>

          <div className="flex flex-col gap-2 w-full md:w-auto">
            <Button variant="outline" className="w-full md:w-auto" disabled>
              <CreditCard className="size-4 mr-2" />
              Update Payment Method
            </Button>
            <p className="text-xs text-center text-muted-foreground">
              Billing is managed by administrators.
            </p>
          </div>
        </div>
      </div>

      {/* Upgrade request status banners */}
      {pendingRequest && (
        <Alert className="border-yellow-500/30 bg-yellow-500/5">
          <Clock className="size-4 text-yellow-600" />
          <AlertDescription className="text-yellow-700 dark:text-yellow-400">
            <span className="font-semibold">Upgrade request pending</span> — You have a pending request to upgrade to{" "}
            <span className="font-semibold">{pendingRequest.requested_plan?.name}</span>. An administrator will review it shortly.
            {pendingRequest.user_note && (
              <span className="block mt-1 text-xs opacity-75">Your note: {pendingRequest.user_note}</span>
            )}
          </AlertDescription>
        </Alert>
      )}

      {approvedRequest && (
        <Alert className="border-green-500/30 bg-green-500/5">
          <CheckCircle2 className="size-4 text-green-600" />
          <AlertDescription className="text-green-700 dark:text-green-400">
            <span className="font-semibold">Upgrade approved!</span> Your plan has been upgraded to{" "}
            <span className="font-semibold">{approvedRequest.requested_plan?.name}</span>.
            {approvedRequest.admin_note && (
              <span className="block mt-1 text-xs opacity-75">Admin note: {approvedRequest.admin_note}</span>
            )}
          </AlertDescription>
        </Alert>
      )}

      {rejectedRequest && (
        <Alert className="border-red-500/30 bg-red-500/5">
          <XCircle className="size-4 text-red-600" />
          <AlertDescription className="text-red-700 dark:text-red-400">
            <span className="font-semibold">Upgrade request rejected.</span>{" "}
            {rejectedRequest.admin_note
              ? `Admin note: ${rejectedRequest.admin_note}`
              : "Please contact support for more details."}
          </AlertDescription>
        </Alert>
      )}

      {!pendingRequest && !approvedRequest && (
        <Alert>
          <AlertDescription>
            For the current preview phase, subscription upgrades are processed manually by an administrator. Click "Request Upgrade" on any plan below.
          </AlertDescription>
        </Alert>
      )}

      {/* Plans grid */}
      <div>
        <h3 className="text-xl font-semibold mb-6">Available Plans</h3>
        <div className="grid md:grid-cols-3 gap-6">
          {plans.map((plan) => {
            const isCurrent = currentPlan?.id === plan.id;
            const hasPendingForThisPlan = pendingRequest?.requested_plan_id === plan.id;
            // Approved request pointing to this plan — subscription may not have reloaded yet
            const hasApprovedForThisPlan = approvedRequest?.requested_plan_id === plan.id && !isCurrent;
            const isDisabled = isCurrent || hasPendingForThisPlan || hasApprovedForThisPlan || upgradeMutation.isPending;

            let buttonLabel = "Request Upgrade";
            if (isCurrent) buttonLabel = "Current Plan";
            else if (hasPendingForThisPlan) buttonLabel = "Request Pending…";
            else if (hasApprovedForThisPlan) buttonLabel = "Upgrade Approved ✓";
            else if (upgradeMutation.isPending) buttonLabel = "Submitting…";

            return (
              <div
                key={plan.id}
                className={`relative flex flex-col p-6 rounded-2xl border transition-all duration-200 ${
                  isCurrent
                    ? "border-primary ring-1 ring-primary/20 shadow-md"
                    : "border-border hover:border-primary/50 hover:shadow-sm"
                }`}
              >
                {isCurrent && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                    <span className="bg-primary text-primary-foreground text-xs font-semibold px-3 py-1 rounded-full shadow-sm">
                      Current Plan
                    </span>
                  </div>
                )}

                <div className="mb-6 mt-2">
                  <h4 className="text-lg font-semibold">{plan.name}</h4>
                  <p className="text-sm text-muted-foreground mt-2 line-clamp-2 h-10">
                    {plan.description}
                  </p>
                </div>

                <div className="mb-6 flex items-baseline gap-1">
                  <span className="text-4xl font-bold tracking-tight">
                    ${plan.price_monthly / 100}
                  </span>
                  <span className="text-muted-foreground text-sm font-medium">/mo</span>
                </div>

                <div className="flex-1">
                  <ul className="space-y-3 mb-8">
                    {plan.plan_features
                      .filter((pf) => pf.enabled)
                      .map((pf) => (
                        <li key={pf.id} className="flex items-start gap-3">
                          <CheckCircle2 className="size-5 text-primary shrink-0" />
                          <span className="text-sm text-muted-foreground">
                            {pf.feature?.name}{" "}
                            {pf.limit > 0
                              ? `(up to ${pf.limit})`
                              : pf.limit === -1
                              ? "(Unlimited)"
                              : ""}
                          </span>
                        </li>
                      ))}
                  </ul>
                </div>

                <Button
                  variant={isCurrent ? "outline" : "default"}
                  className="w-full rounded-xl"
                  disabled={isDisabled}
                  onClick={() => {
                    if (!isDisabled) {
                      upgradeMutation.mutate({ planId: plan.id });
                    }
                  }}
                >
                  {buttonLabel}
                </Button>

                {upgradeMutation.isError && !isCurrent && (
                  <p className="text-xs text-red-600 mt-2 text-center">
                    Failed to submit request. Please try again.
                  </p>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

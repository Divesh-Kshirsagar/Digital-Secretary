import React, { createContext, useContext } from "react";
import { getEntitlements, getSubscription } from "../api";
import { useAuth } from "@/features/auth/hooks/useAuth";
import { useQuery } from "@tanstack/react-query";

import type { components } from "@/api-types";
type Entitlements = components["schemas"]["EntitlementsRead"];
type Subscription = components["schemas"]["SubscriptionRead"];

interface BillingContextType {
  entitlements: Entitlements | null;
  subscription: Subscription | null;
  isLoading: boolean;
  refresh: () => Promise<void>;
  hasFeature: (slug: string) => boolean;
  getLimit: (slug: string) => number | undefined;
}

const BillingContext = createContext<BillingContextType | undefined>(undefined);

export function BillingProvider({ children }: { children: React.ReactNode }) {
  const { user } = useAuth();

  const { data: entitlements, isLoading: entLoading, refetch: refetchEnt } = useQuery({
    queryKey: ["entitlements"],
    queryFn: getEntitlements,
    enabled: !!user,
    staleTime: 0,
    refetchOnWindowFocus: true,
  });

  const { data: subscription, isLoading: subLoading, refetch: refetchSub } = useQuery({
    queryKey: ["subscription"],
    queryFn: getSubscription,
    enabled: !!user,
    staleTime: 0,
    refetchOnWindowFocus: true,
  });

  const isLoading = entLoading || subLoading;

  const refresh = React.useCallback(async () => {
    await Promise.all([refetchEnt(), refetchSub()]);
  }, [refetchEnt, refetchSub]);

  const hasFeature = (slug: string) => {
    if (!entitlements) return false;
    return !!entitlements.features[slug];
  };

  const getLimit = (slug: string) => {
    if (!entitlements) return undefined;
    return entitlements.limits[slug];
  };

  return (
    <BillingContext.Provider value={{ entitlements: entitlements || null, subscription: subscription || null, isLoading, refresh, hasFeature, getLimit }}>
      {children}
    </BillingContext.Provider>
  );
}

export function useBilling() {
  const context = useContext(BillingContext);
  if (context === undefined) {
    throw new Error("useBilling must be used within a BillingProvider");
  }
  return context;
}

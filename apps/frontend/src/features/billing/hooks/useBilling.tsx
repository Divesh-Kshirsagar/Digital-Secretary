import React, { createContext, useContext, useEffect, useState } from "react";
import { getEntitlements, getSubscription } from "../api";
import { useAuth } from "@/features/auth/hooks/useAuth";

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
  const [entitlements, setEntitlements] = useState<Entitlements | null>(null);
  const [subscription, setSubscription] = useState<Subscription | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const loadBillingState = async () => {
    if (!user) {
      setEntitlements(null);
      setSubscription(null);
      setIsLoading(false);
      return;
    }
    
    setIsLoading(true);
    try {
      const [entData, subData] = await Promise.all([
        getEntitlements(),
        getSubscription()
      ]);
      setEntitlements(entData || null);
      setSubscription(subData || null);
    } catch (e) {
      console.error("Failed to load billing state", e);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadBillingState();
  }, [user]);

  const hasFeature = (slug: string) => {
    if (!entitlements) return false;
    return !!entitlements.features[slug];
  };

  const getLimit = (slug: string) => {
    if (!entitlements) return undefined;
    return entitlements.limits[slug];
  };

  return (
    <BillingContext.Provider value={{ entitlements, subscription, isLoading, refresh: loadBillingState, hasFeature, getLimit }}>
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

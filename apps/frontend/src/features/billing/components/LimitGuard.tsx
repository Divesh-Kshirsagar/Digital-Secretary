import React from "react";
import { useBilling } from "../hooks/useBilling";
import { Button } from "@/components/ui/button";
import { Link } from "react-router";
import { AlertCircle } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

interface LimitGuardProps {
  featureSlug: string;
  currentUsage: number;
  children: React.ReactNode;
}

export function LimitGuard({ featureSlug, currentUsage, children }: LimitGuardProps) {
  const { getLimit, isLoading } = useBilling();

  if (isLoading) {
    return <div className="animate-pulse h-10 w-full bg-muted rounded-md" />;
  }

  const limit = getLimit(featureSlug);
  
  // -1 implies unlimited, or undefined implies no entitlement
  if (limit === undefined || (limit !== -1 && currentUsage >= limit)) {
    return (
      <Alert variant="destructive" className="mb-4">
        <AlertCircle className="size-4" />
        <AlertTitle>Limit Reached</AlertTitle>
        <AlertDescription className="flex items-center justify-between mt-2">
          <span>You have reached the maximum limit for this resource.</span>
          <Button variant="outline" size="sm" asChild>
            <Link to="/settings/billing">Upgrade</Link>
          </Button>
        </AlertDescription>
      </Alert>
    );
  }

  return <>{children}</>;
}

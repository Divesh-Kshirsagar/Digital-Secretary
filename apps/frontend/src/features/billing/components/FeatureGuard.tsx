import React from "react";
import { useBilling } from "../hooks/useBilling";
import { Button } from "@/components/ui/button";
import { Link } from "react-router";
import { Lock } from "lucide-react";

interface FeatureGuardProps {
  featureSlug: string;
  children: React.ReactNode;
  fallback?: React.ReactNode;
  showUpgradePrompt?: boolean;
}

export function FeatureGuard({ featureSlug, children, fallback, showUpgradePrompt = false }: FeatureGuardProps) {
  const { hasFeature, isLoading } = useBilling();

  if (isLoading) {
    return <div className="animate-pulse h-10 w-full bg-muted rounded-md" />;
  }

  if (hasFeature(featureSlug)) {
    return <>{children}</>;
  }

  if (fallback) {
    return <>{fallback}</>;
  }

  if (showUpgradePrompt) {
    return (
      <div className="flex flex-col items-center justify-center p-8 border border-dashed border-border rounded-lg bg-muted/50 text-center">
        <div className="size-12 rounded-full bg-primary/10 flex items-center justify-center mb-4">
          <Lock className="size-6 text-primary" />
        </div>
        <h3 className="text-lg font-semibold mb-2">Pro Feature</h3>
        <p className="text-sm text-muted-foreground mb-4 max-w-sm">
          Upgrade your plan to unlock this feature and take your workspace to the next level.
        </p>
        <Button asChild>
          <Link to="/settings/billing">Upgrade Plan</Link>
        </Button>
      </div>
    );
  }

  return null; // Silent block if no fallback/prompt
}

import React from "react";
import { Badge } from "@/components/ui/badge";
import { Folder, Hash, Tag, Target, Layers } from "lucide-react";
import { Context } from "../types";

export const ICONS = {
  folder: Folder,
  hash: Hash,
  tag: Tag,
  target: Target,
  layers: Layers,
};

interface ContextBadgeProps {
  context: Context;
  className?: string;
}

export function ContextBadge({ context, className }: ContextBadgeProps) {
  const IconComponent = context.icon && ICONS[context.icon as keyof typeof ICONS] 
    ? ICONS[context.icon as keyof typeof ICONS] 
    : Folder;

  // Use a fallback color if not specified
  const badgeColor = context.color || "bg-secondary text-secondary-foreground";
  
  // Custom styles for hex colors vs tailwind classes
  const style = context.color?.startsWith("#") 
    ? { backgroundColor: `${context.color}20`, color: context.color, borderColor: `${context.color}40` } 
    : {};

  return (
    <Badge 
      variant="outline" 
      className={`flex items-center gap-1.5 font-medium transition-colors ${
        !context.color?.startsWith("#") ? badgeColor : ""
      } ${className || ""}`}
      style={style}
    >
      <IconComponent className="size-3" />
      <span>{context.name}</span>
    </Badge>
  );
}

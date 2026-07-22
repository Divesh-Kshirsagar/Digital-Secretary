import React, { useState } from "react";
import { Button } from "@/components/ui/button";
import { Plus, ChevronRight, ChevronDown, MoreVertical, Edit, Trash2 } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { useContexts } from "../hooks";
import { ContextTreeItem, Context } from "../types";
import { ContextBadge } from "./ContextBadge";
import { ContextManager } from "./ContextManager";
import { useConfirm } from "@/components/ui/confirm-dialog"; // Assume we have a generic confirm dialog, or just use window.confirm for now if not.

interface ContextExplorerProps {
  projectId: string;
}

const ContextTreeNode = ({ 
  node, 
  level = 0,
  onEdit,
  onDelete
}: { 
  node: ContextTreeItem; 
  level?: number;
  onEdit: (ctx: Context) => void;
  onDelete: (ctx: Context) => void;
}) => {
  const [isExpanded, setIsExpanded] = useState(true);
  const hasChildren = node.children && node.children.length > 0;

  return (
    <div className="flex flex-col">
      <div 
        className="flex items-center gap-2 py-1.5 px-2 rounded-md hover:bg-muted/50 group"
        style={{ paddingLeft: `${level * 16 + 8}px` }}
      >
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className={`p-0.5 rounded hover:bg-muted shrink-0 ${!hasChildren && "invisible"}`}
        >
          {isExpanded ? <ChevronDown className="size-4" /> : <ChevronRight className="size-4" />}
        </button>
        
        <div className="flex-1 flex items-center min-w-0">
          <ContextBadge context={node} />
        </div>

        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon" className="size-6 opacity-0 group-hover:opacity-100 h-6 w-6">
              <MoreVertical className="size-3.5" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-40">
            <DropdownMenuItem onClick={() => onEdit(node)}>
              <Edit className="size-4 mr-2" />
              Edit Context
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => onDelete(node)} className="text-red-600 focus:text-red-600">
              <Trash2 className="size-4 mr-2" />
              Delete Context
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
      
      {isExpanded && hasChildren && (
        <div className="flex flex-col">
          {node.children.map((child) => (
            <ContextTreeNode 
              key={child.id} 
              node={child} 
              level={level + 1} 
              onEdit={onEdit}
              onDelete={onDelete}
            />
          ))}
        </div>
      )}
    </div>
  );
};

export function ContextExplorer({ projectId }: ContextExplorerProps) {
  const { contexts, isLoading, isError, createContext, updateContext, deleteContext } = useContexts(projectId);
  const [managerOpen, setManagerOpen] = useState(false);
  const [editingContext, setEditingContext] = useState<Context | null>(null);

  const handleCreateNew = () => {
    setEditingContext(null);
    setManagerOpen(true);
  };

  const handleEdit = (ctx: Context) => {
    setEditingContext(ctx);
    setManagerOpen(true);
  };

  const handleDelete = async (ctx: Context) => {
    if (window.confirm(`Are you sure you want to delete the context "${ctx.name}"? All its sub-contexts will also be deleted.`)) {
      await deleteContext(ctx.id);
    }
  };

  const handleSave = async (data: any) => {
    if (editingContext) {
      await updateContext({ contextId: editingContext.id, data });
    } else {
      await createContext(data);
    }
  };

  if (isLoading) {
    return <div className="p-4 text-sm text-muted-foreground animate-pulse">Loading contexts...</div>;
  }

  if (isError) {
    return <div className="p-4 text-sm text-red-500">Failed to load contexts.</div>;
  }

  return (
    <div className="flex flex-col h-full bg-background border-r border-border w-64">
      <div className="p-4 border-b border-border flex items-center justify-between">
        <h3 className="font-semibold text-sm">Contexts</h3>
        <Button variant="ghost" size="icon" className="size-7" onClick={handleCreateNew}>
          <Plus className="size-4" />
        </Button>
      </div>
      
      <div className="flex-1 overflow-y-auto p-2">
        {contexts.length === 0 ? (
          <div className="text-center p-4 text-sm text-muted-foreground">
            No contexts yet. Create one to organize your project.
          </div>
        ) : (
          <div className="flex flex-col">
            {(contexts as ContextTreeItem[]).map((node) => (
              <ContextTreeNode 
                key={node.id} 
                node={node} 
                onEdit={handleEdit} 
                onDelete={handleDelete} 
              />
            ))}
          </div>
        )}
      </div>

      <ContextManager
        projectId={projectId}
        isOpen={managerOpen}
        onClose={() => setManagerOpen(false)}
        onSave={handleSave}
        initialData={editingContext}
        availableParents={contexts as ContextTreeItem[]}
      />
    </div>
  );
}

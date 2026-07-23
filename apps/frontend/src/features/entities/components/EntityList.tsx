import { useParams } from "react-router";
import { useQuery } from "@tanstack/react-query";
import { listEntitiesApiV1ProjectsProjectIdEntitiesGetOptions } from "@/client/@tanstack/react-query.gen";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";

interface EntityListProps {
  contextId?: string;
  onSelectEntity: (entityId: string) => void;
}

export function EntityList({ contextId, onSelectEntity }: EntityListProps) {
  const { projectId } = useParams<{ projectId: string }>();

  const { data, isLoading } = useQuery(
    listEntitiesApiV1ProjectsProjectIdEntitiesGetOptions({
      path: { project_id: projectId! },
      query: { context_id: contextId },
    })
  );

  if (isLoading) {
    return (
      <div className="space-y-2 p-4">
        <Skeleton className="h-8 w-full" />
        <Skeleton className="h-8 w-full" />
        <Skeleton className="h-8 w-full" />
      </div>
    );
  }

  const entities = data?.data || [];

  if (entities.length === 0) {
    return (
      <div className="p-8 text-center text-sm text-muted-foreground border border-dashed rounded-lg">
        No items found in this context. Create one to get started!
      </div>
    );
  }

  return (
    <div className="border rounded-md">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Title</TableHead>
            <TableHead>Type</TableHead>
            <TableHead>Status</TableHead>
            <TableHead>Priority</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {entities.map((entity) => (
            <TableRow
              key={entity.id}
              className="cursor-pointer hover:bg-muted/50 transition-colors"
              onClick={() => onSelectEntity(entity.id)}
            >
              <TableCell className="font-medium">{entity.title}</TableCell>
              <TableCell>
                <Badge variant="outline" className="text-xs font-mono">{entity.type}</Badge>
              </TableCell>
              <TableCell>
                <Badge variant="secondary" className="text-xs">{entity.status}</Badge>
              </TableCell>
              <TableCell>
                <Badge variant={entity.priority === "HIGH" || entity.priority === "URGENT" ? "destructive" : "default"} className="text-xs">
                  {entity.priority}
                </Badge>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}

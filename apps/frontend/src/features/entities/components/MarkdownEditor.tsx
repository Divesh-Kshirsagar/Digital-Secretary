import { useState, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { useQueryClient, useMutation } from "@tanstack/react-query";
import { updateDocumentApiV1ProjectsProjectIdEntitiesEntityIdDocumentPutMutation } from "@/client/@tanstack/react-query.gen";

import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

interface MarkdownEditorProps {
  projectId: string;
  entityId: string;
  initialContent?: string;
}

export function MarkdownEditor({ projectId, entityId, initialContent = "" }: MarkdownEditorProps) {
  const [content, setContent] = useState(initialContent);
  const [isDirty, setIsDirty] = useState(false);
  const queryClient = useQueryClient();

  useEffect(() => {
    setContent(initialContent);
    setIsDirty(false);
  }, [initialContent]);

  const updateMutation = useMutation({
    ...updateDocumentApiV1ProjectsProjectIdEntitiesEntityIdDocumentPutMutation(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["getEntityApiV1ProjectsProjectIdEntitiesEntityIdGet", entityId] });
      setIsDirty(false);
    },
  });

  const handleSave = () => {
    updateMutation.mutate({
      path: { project_id: projectId, entity_id: entityId },
      body: { content },
    });
  };

  return (
    <div className="border rounded-md bg-card flex flex-col h-full min-h-[400px]">
      <Tabs defaultValue="edit" className="flex-1 flex flex-col">
        <div className="flex items-center justify-between border-b px-4 py-2">
          <TabsList className="h-8">
            <TabsTrigger value="edit" className="text-xs">Edit</TabsTrigger>
            <TabsTrigger value="preview" className="text-xs">Preview</TabsTrigger>
          </TabsList>
          
          <Button 
            size="sm" 
            onClick={handleSave} 
            disabled={!isDirty || updateMutation.isPending}
            className="h-8"
          >
            {updateMutation.isPending ? "Saving..." : "Save Document"}
          </Button>
        </div>

        <TabsContent value="edit" className="flex-1 p-0 m-0 border-none outline-none data-[state=active]:flex">
          <Textarea
            value={content}
            onChange={(e) => {
              setContent(e.target.value);
              setIsDirty(true);
            }}
            placeholder="Write your entity document here using Markdown..."
            className="flex-1 min-h-[400px] border-0 rounded-none focus-visible:ring-0 resize-none p-4 font-mono text-sm"
          />
        </TabsContent>

        <TabsContent value="preview" className="flex-1 p-4 m-0 overflow-auto bg-muted/20 data-[state=active]:block">
          {content ? (
            <div className="prose prose-sm dark:prose-invert max-w-none">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {content}
              </ReactMarkdown>
            </div>
          ) : (
            <div className="text-center text-sm text-muted-foreground mt-8">
              Nothing to preview.
            </div>
          )}
        </TabsContent>
      </Tabs>
    </div>
  );
}

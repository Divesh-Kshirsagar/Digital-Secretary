export interface Context {
  id: string;
  project_id: string;
  parent_id: string | null;
  name: string;
  description: string | null;
  color: string | null;
  icon: string | null;
  is_deleted: boolean;
  created_at: string;
  updated_at: string;
}

export interface ContextTreeItem extends Context {
  children: ContextTreeItem[];
}

export interface CreateContextPayload {
  name: string;
  description?: string;
  color?: string;
  icon?: string;
  parent_id?: string;
}

export interface UpdateContextPayload {
  name?: string;
  description?: string;
  color?: string;
  icon?: string;
  parent_id?: string;
}

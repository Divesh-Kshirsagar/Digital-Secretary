from sqladmin import ModelView
from .models import Context


class ContextAdmin(ModelView, model=Context):
    column_list = [Context.id, Context.name, Context.project_id, Context.parent_id]
    column_searchable_list = [Context.name]
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True
    icon = "fa-solid fa-folder-tree"

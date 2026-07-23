from sqladmin import ModelView
from .models import (
    Project,
    ProjectPreferences,
    ProjectSecretaryPreferences,
    ProjectMember,
)


class ProjectAdmin(ModelView, model=Project):
    name = "Project"
    name_plural = "Projects"
    icon = "fa-solid fa-folder"
    column_list = [
        "id",
        "org_id",
        "name",
        "slug",
        "status",
        "created_by",
        "is_deleted",
        "created_at",
    ]
    column_searchable_list = ["name", "slug"]
    column_sortable_list = ["name", "status", "created_at"]
    can_create = True
    can_edit = True
    can_delete = False


class ProjectPreferencesAdmin(ModelView, model=ProjectPreferences):
    name = "Project Preferences"
    name_plural = "Project Preferences"
    icon = "fa-solid fa-sliders"
    column_list = ["id", "project_id", "default_view", "default_layout", "timezone"]
    can_create = False
    can_edit = True
    can_delete = False


class ProjectSecretaryPreferencesAdmin(ModelView, model=ProjectSecretaryPreferences):
    name = "Secretary Preferences"
    name_plural = "Secretary Preferences"
    icon = "fa-solid fa-robot"
    column_list = ["id", "project_id", "ai_tone", "ai_autonomy_level", "auto_capture"]
    can_create = False
    can_edit = True
    can_delete = False


class ProjectMemberAdmin(ModelView, model=ProjectMember):
    name = "Project Member"
    name_plural = "Project Members"
    icon = "fa-solid fa-user-tie"
    column_list = ["id", "project_id", "user_id", "role", "is_deleted", "created_at"]
    can_create = True
    can_edit = True
    can_delete = False

from sqladmin import ModelView
from .models import Organization, OrganizationMember, OrganizationInvite


class OrganizationAdmin(ModelView, model=Organization):
    name = "Organization"
    name_plural = "Organizations"
    icon = "fa-solid fa-building"
    column_list = ["id", "name", "slug", "owner_id", "is_deleted", "created_at"]
    column_searchable_list = ["name", "slug"]
    column_sortable_list = ["name", "created_at"]
    can_create = True
    can_edit = True
    can_delete = False  # Soft delete only


class OrganizationMemberAdmin(ModelView, model=OrganizationMember):
    name = "Organization Member"
    name_plural = "Organization Members"
    icon = "fa-solid fa-users"
    column_list = ["id", "org_id", "user_id", "role", "is_deleted", "created_at"]
    column_sortable_list = ["role", "created_at"]
    can_create = True
    can_edit = True
    can_delete = False


class OrganizationInviteAdmin(ModelView, model=OrganizationInvite):
    name = "Organization Invite"
    name_plural = "Organization Invites"
    icon = "fa-solid fa-envelope"
    column_list = ["id", "org_id", "email", "role", "status", "created_at"]
    column_searchable_list = ["email"]
    can_create = False
    can_edit = True
    can_delete = False

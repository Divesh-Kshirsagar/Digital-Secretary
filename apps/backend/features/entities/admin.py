from sqladmin import ModelView
from .models import (
    Entity,
    EntityDocument,
    EntityAssignment,
    EntitySchedule,
    EntityMetadata,
)


class EntityAdmin(ModelView, model=Entity):
    column_list = [
        Entity.id,
        Entity.title,
        Entity.type,
        Entity.status,
        Entity.priority,
        Entity.project_id,
    ]
    column_searchable_list = [Entity.title, Entity.type, Entity.status]
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True
    icon = "fa-solid fa-cube"


class EntityDocumentAdmin(ModelView, model=EntityDocument):
    column_list = [EntityDocument.id, EntityDocument.entity_id, EntityDocument.format]
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True
    icon = "fa-solid fa-file-lines"


class EntityAssignmentAdmin(ModelView, model=EntityAssignment):
    column_list = [
        EntityAssignment.id,
        EntityAssignment.entity_id,
        EntityAssignment.user_id,
        EntityAssignment.role,
    ]
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True
    icon = "fa-solid fa-user-plus"


class EntityScheduleAdmin(ModelView, model=EntitySchedule):
    column_list = [
        EntitySchedule.id,
        EntitySchedule.entity_id,
        EntitySchedule.due_date,
        EntitySchedule.start_date,
    ]
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True
    icon = "fa-solid fa-calendar"


class EntityMetadataAdmin(ModelView, model=EntityMetadata):
    column_list = [EntityMetadata.id, EntityMetadata.entity_id]
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True
    icon = "fa-solid fa-tags"

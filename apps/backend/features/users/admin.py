from sqladmin import ModelView
from .models import User, UserPreference


class UserAdmin(ModelView, model=User):
    column_list = [
        User.id,
        User.name,
        User.email,
        User.status,
        User.is_superuser,
        User.is_staff,
    ]
    column_searchable_list = [User.name, User.email]
    column_sortable_list = [User.name, User.created_at, User.status]
    column_default_sort = ("created_at", True)

    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-user"


class UserPreferenceAdmin(ModelView, model=UserPreference):
    column_list = [
        UserPreference.user_id,
        UserPreference.theme,
        UserPreference.language,
    ]
    column_searchable_list = [UserPreference.user_id]

    name = "User Preference"
    name_plural = "User Preferences"
    icon = "fa-solid fa-gear"

from sqladmin import ModelView
from .models import Plan, Customer, Subscription, Feature, PlanFeature, UpgradeRequest, UpgradeRequestStatus

class PlanAdmin(ModelView, model=Plan):
    column_list = [Plan.id, Plan.name, Plan.slug, Plan.price_monthly, Plan.is_active]
    column_searchable_list = [Plan.name, Plan.slug]
    name = "Billing Plan"
    name_plural = "Billing Plans"
    icon = "fa-solid fa-tags"

class FeatureAdmin(ModelView, model=Feature):
    column_list = [Feature.id, Feature.name, Feature.slug]
    column_searchable_list = [Feature.name, Feature.slug]
    name = "Feature"
    name_plural = "Features"
    icon = "fa-solid fa-star"

class PlanFeatureAdmin(ModelView, model=PlanFeature):
    column_list = [PlanFeature.id, PlanFeature.plan_id, PlanFeature.feature_id, PlanFeature.limit, PlanFeature.enabled]
    name = "Plan Feature"
    name_plural = "Plan Features"
    icon = "fa-solid fa-link"

class CustomerAdmin(ModelView, model=Customer):
    column_list = [Customer.id, Customer.user_id, Customer.email]
    column_searchable_list = [Customer.email]
    name = "Billing Customer"
    name_plural = "Billing Customers"
    icon = "fa-solid fa-users"

class SubscriptionAdmin(ModelView, model=Subscription):
    column_list = [Subscription.id, Subscription.customer_id, Subscription.plan_id, Subscription.status]
    column_searchable_list = [Subscription.id]
    column_editable_list = [Subscription.plan_id, Subscription.status]
    name = "Subscription"
    name_plural = "Subscriptions"
    icon = "fa-solid fa-file-invoice-dollar"

class UpgradeRequestAdmin(ModelView, model=UpgradeRequest):
    # Show pending requests prominently
    column_list = [
        UpgradeRequest.id,
        UpgradeRequest.customer_id,
        UpgradeRequest.requested_plan_id,
        UpgradeRequest.status,
        UpgradeRequest.user_note,
        UpgradeRequest.admin_note,
        UpgradeRequest.created_at,
    ]
    column_searchable_list = [UpgradeRequest.status]
    column_sortable_list = [UpgradeRequest.created_at, UpgradeRequest.status]
    # Allow admin to change status and add a note inline
    column_editable_list = [UpgradeRequest.status, UpgradeRequest.admin_note]
    # Default sort: newest pending first
    column_default_sort = [(UpgradeRequest.created_at, True)]
    name = "Upgrade Request"
    name_plural = "Upgrade Requests"
    icon = "fa-solid fa-arrow-up-right-dots"
    # Show only PENDING by default in the list
    # (admin can clear the filter to see all)

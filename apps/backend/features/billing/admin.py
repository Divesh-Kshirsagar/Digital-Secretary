from sqladmin import ModelView
from .models import Plan, Customer, Subscription, Feature, PlanFeature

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
    name = "Subscription"
    name_plural = "Subscriptions"
    icon = "fa-solid fa-file-invoice-dollar"

from sqladmin import ModelView, action
from starlette.requests import Request
from starlette.responses import RedirectResponse
from sqlalchemy import select
from core.database import AsyncSessionLocal
from .models import (
    Plan,
    Customer,
    Subscription,
    Feature,
    PlanFeature,
    UpgradeRequest,
    UpgradeRequestStatus,
)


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
    column_list = [
        PlanFeature.id,
        PlanFeature.plan_id,
        PlanFeature.feature_id,
        PlanFeature.limit,
        PlanFeature.enabled,
    ]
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
    column_list = [
        Subscription.id,
        Subscription.customer_id,
        Subscription.plan_id,
        Subscription.status,
    ]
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
    # Allow admin to add a note inline. Removed status to force using the action.
    column_editable_list = [UpgradeRequest.admin_note]
    # Default sort: newest pending first
    column_default_sort = [(UpgradeRequest.created_at, True)]
    name = "Upgrade Request"
    name_plural = "Upgrade Requests"
    icon = "fa-solid fa-arrow-up-right-dots"

    @action(
        name="approve_request",
        label="Approve & Upgrade",
        confirmation_message="This will mark the request as APPROVED and upgrade the user's subscription. Continue?",
        add_in_detail=True,
        add_in_list=True,
    )
    async def approve_request_action(
        self, request: Request, pks: list
    ) -> RedirectResponse:
        async with AsyncSessionLocal() as session:
            for pk in pks:
                req_stmt = select(UpgradeRequest).where(UpgradeRequest.id == pk)
                result = await session.execute(req_stmt)
                upgrade_req = result.scalar_one_or_none()
                if not upgrade_req:
                    continue

                # Mark as approved
                upgrade_req.status = UpgradeRequestStatus.APPROVED

                # Find their active subscription
                sub_stmt = (
                    select(Subscription)
                    .where(
                        Subscription.customer_id == upgrade_req.customer_id,
                        Subscription.is_deleted == False,
                    )
                    .order_by(Subscription.created_at.desc())
                )
                sub_result = await session.execute(sub_stmt)
                sub = sub_result.scalar_one_or_none()

                if sub:
                    sub.plan_id = upgrade_req.requested_plan_id

            await session.commit()

        referer = request.headers.get(
            "Referer", request.url_for("admin:list", identity="upgraderequest")
        )
        return RedirectResponse(referer, status_code=302)

    @action(
        name="reject_request",
        label="Reject Request",
        confirmation_message="This will mark the request as REJECTED. Continue?",
        add_in_detail=True,
        add_in_list=True,
    )
    async def reject_request_action(
        self, request: Request, pks: list
    ) -> RedirectResponse:
        async with AsyncSessionLocal() as session:
            for pk in pks:
                req_stmt = select(UpgradeRequest).where(UpgradeRequest.id == pk)
                result = await session.execute(req_stmt)
                upgrade_req = result.scalar_one_or_none()
                if not upgrade_req:
                    continue

                upgrade_req.status = UpgradeRequestStatus.REJECTED

            await session.commit()

        referer = request.headers.get(
            "Referer", request.url_for("admin:list", identity="upgraderequest")
        )
        return RedirectResponse(referer, status_code=302)

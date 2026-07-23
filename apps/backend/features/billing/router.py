from fastapi import APIRouter, Depends
from typing import List, Optional

from core.schemas import StandardResponse
from features.users.models import User
from features.auth.dependencies import get_current_user
from .schemas import (
    PlanRead,
    SubscriptionRead,
    EntitlementsRead,
    UpgradeRequestCreate,
    UpgradeRequestRead,
)
from .service import BillingService, EntitlementService
from .dependencies import get_billing_service, get_entitlement_service

router = APIRouter(prefix="/api/v1/billing", tags=["Billing"])


@router.get("/plans", response_model=StandardResponse[List[PlanRead]])
async def get_plans(billing_service: BillingService = Depends(get_billing_service)):
    """List all active billing plans."""
    plans = await billing_service.get_plans()
    return StandardResponse(data=[PlanRead.model_validate(p) for p in plans])


@router.get("/subscription", response_model=StandardResponse[SubscriptionRead | None])
async def get_subscription(
    current_user: User = Depends(get_current_user),
    billing_service: BillingService = Depends(get_billing_service),
):
    """Get the active subscription for the current user."""
    subscription = await billing_service.get_subscription(current_user.id)
    if not subscription:
        return StandardResponse(data=None)
    return StandardResponse(data=SubscriptionRead.model_validate(subscription))


@router.get("/entitlements", response_model=StandardResponse[EntitlementsRead])
async def get_entitlements(
    current_user: User = Depends(get_current_user),
    entitlement_service: EntitlementService = Depends(get_entitlement_service),
):
    """Get the calculated entitlements for the current user."""
    entitlements = await entitlement_service.get_user_entitlements(current_user.id)
    return StandardResponse(data=EntitlementsRead(**entitlements))


@router.post(
    "/upgrade-request",
    response_model=StandardResponse[UpgradeRequestRead],
    status_code=201,
)
async def submit_upgrade_request(
    req: UpgradeRequestCreate,
    current_user: User = Depends(get_current_user),
    billing_service: BillingService = Depends(get_billing_service),
):
    """Submit an upgrade request to a different plan."""
    customer = await billing_service.get_or_create_customer(
        current_user.id, current_user.email
    )
    upgrade_req = await billing_service.repository.create_upgrade_request(
        customer_id=customer.id,
        requested_plan_id=req.requested_plan_id,
        user_note=req.user_note,
    )
    return StandardResponse(data=UpgradeRequestRead.model_validate(upgrade_req))


@router.get(
    "/upgrade-request", response_model=StandardResponse[Optional[UpgradeRequestRead]]
)
async def get_my_upgrade_request(
    current_user: User = Depends(get_current_user),
    billing_service: BillingService = Depends(get_billing_service),
):
    """Get the current user's latest upgrade request."""
    customer = await billing_service.repository.get_customer_by_user_id(current_user.id)
    if not customer:
        return StandardResponse(data=None)
    upgrade_req = await billing_service.repository.get_upgrade_request_by_customer(
        customer.id
    )
    if not upgrade_req:
        return StandardResponse(data=None)
    return StandardResponse(data=UpgradeRequestRead.model_validate(upgrade_req))

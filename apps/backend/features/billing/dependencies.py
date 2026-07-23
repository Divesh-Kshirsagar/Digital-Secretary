from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from features.users.models import User
from features.auth.dependencies import get_current_user

from .repository import BillingRepository
from .service import BillingService, EntitlementService


def get_billing_service(session: AsyncSession = Depends(get_db)) -> BillingService:
    repo = BillingRepository(session)
    return BillingService(repo)


def get_entitlement_service(
    session: AsyncSession = Depends(get_db),
) -> EntitlementService:
    repo = BillingRepository(session)
    return EntitlementService(repo)


class RequireFeature:
    """
    Dependency generator for route-level feature entitlement enforcement.
    Usage: @router.get("/pro-data", dependencies=[Depends(RequireFeature("pro-feature"))])
    """

    def __init__(self, feature_slug: str):
        self.feature_slug = feature_slug

    async def __call__(
        self,
        current_user: User = Depends(get_current_user),
        entitlement_service: EntitlementService = Depends(get_entitlement_service),
    ):
        is_entitled = await entitlement_service.can_consume(
            current_user.id, self.feature_slug
        )
        if not is_entitled:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Subscription upgrade required to access feature: {self.feature_slug}",
            )
        return True

import uuid
from typing import Optional, Dict, Any
from .repository import BillingRepository
from .models import SubscriptionStatus

class EntitlementService:
    def __init__(self, repository: BillingRepository):
        self.repository = repository

    async def get_user_entitlements(self, user_id: uuid.UUID) -> Dict[str, Any]:
        """
        Returns a structured dictionary of entitlements.
        If no subscription exists, returns a default 'free' state or empty state.
        """
        customer = await self.repository.get_customer_by_user_id(user_id)
        
        default_entitlements = {
            "plan_slug": None,
            "status": None,
            "features": {},
            "limits": {}
        }
        
        if not customer:
            return default_entitlements
            
        sub = await self.repository.get_active_subscription_for_customer(customer.id)
        
        if not sub or not sub.plan:
            return default_entitlements
            
        if sub.status not in (SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIALING):
            default_entitlements["plan_slug"] = sub.plan.slug
            default_entitlements["status"] = sub.status
            return default_entitlements

        # Active or Trialing, so populate features
        features = {}
        limits = {}
        for pf in sub.plan.plan_features:
            if pf.enabled and pf.feature:
                features[pf.feature.slug] = True
                limits[pf.feature.slug] = pf.limit
                
        return {
            "plan_slug": sub.plan.slug,
            "status": sub.status,
            "features": features,
            "limits": limits
        }
        
    async def can_consume(self, user_id: uuid.UUID, feature_slug: str) -> bool:
        """
        Server-side validation to check if a user is entitled to a specific feature.
        """
        entitlements = await self.get_user_entitlements(user_id)
        return entitlements["features"].get(feature_slug, False)


class BillingService:
    def __init__(self, repository: BillingRepository):
        self.repository = repository
        
    async def get_plans(self):
        return await self.repository.get_active_plans()

    async def get_or_create_customer(self, user_id: uuid.UUID, email: str):
        customer = await self.repository.get_customer_by_user_id(user_id)
        if not customer:
            customer = await self.repository.create_customer(user_id, email)
        return customer
        
    async def get_subscription(self, user_id: uuid.UUID):
        customer = await self.repository.get_customer_by_user_id(user_id)
        if not customer:
            # Auto-assign free plan if they don't have a customer record
            from features.users.repository import get_user_by_id
            user = await get_user_by_id(self.repository.session, user_id)
            if user:
                customer = await self.repository.create_customer(user_id, user.email)
            else:
                return None

        sub = await self.repository.get_active_subscription_for_customer(customer.id)
        if not sub:
            # Auto-create free subscription for existing customers without one
            from features.billing.models import Plan, Subscription, SubscriptionStatus
            from sqlalchemy import select
            
            stmt = select(Plan).where(Plan.slug == "free")
            result = await self.repository.session.execute(stmt)
            free_plan = result.scalar_one_or_none()
            
            if free_plan:
                sub = Subscription(
                    customer_id=customer.id,
                    plan_id=free_plan.id,
                    status=SubscriptionStatus.ACTIVE
                )
                self.repository.session.add(sub)
                await self.repository.session.flush()
                # Reload with eager relations
                sub = await self.repository.get_active_subscription_for_customer(customer.id)
                
        return sub

import uuid
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from .models import Plan, Customer, Subscription, Feature, PlanFeature

class BillingRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_active_plans(self) -> List[Plan]:
        stmt = select(Plan).options(
            selectinload(Plan.plan_features).selectinload(PlanFeature.feature)
        ).where(Plan.is_active == True, Plan.is_deleted == False)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_customer_by_user_id(self, user_id: uuid.UUID) -> Optional[Customer]:
        stmt = select(Customer).where(Customer.user_id == user_id, Customer.is_deleted == False)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_active_subscription_for_customer(self, customer_id: uuid.UUID) -> Optional[Subscription]:
        stmt = select(Subscription).options(
            selectinload(Subscription.plan).selectinload(Plan.plan_features).selectinload(PlanFeature.feature)
        ).where(
            Subscription.customer_id == customer_id, 
            Subscription.is_deleted == False
        ).order_by(Subscription.created_at.desc())
        
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def create_customer(self, user_id: uuid.UUID, email: str) -> Customer:
        customer = Customer(user_id=user_id, email=email)
        self.session.add(customer)
        await self.session.flush()
        return customer

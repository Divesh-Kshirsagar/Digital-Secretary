import asyncio
from core.database import AsyncSessionLocal
from features.billing.models import Plan, Feature, PlanFeature
from sqlalchemy import select


async def seed():
    async with AsyncSessionLocal() as session:
        # Create Features
        features_data = [
            {
                "name": "AI Assistant",
                "slug": "ai-assist",
                "description": "Access to AI chat",
            },
            {"name": "Projects", "slug": "projects", "description": "Create projects"},
        ]

        feature_objs = {}
        for fd in features_data:
            stmt = select(Feature).where(Feature.slug == fd["slug"])
            result = await session.execute(stmt)
            feat = result.scalar_one_or_none()
            if not feat:
                feat = Feature(
                    name=fd["name"], slug=fd["slug"], description=fd["description"]
                )
                session.add(feat)
            feature_objs[fd["slug"]] = feat

        await session.flush()

        # Create Free Plan
        stmt = select(Plan).where(Plan.slug == "free")
        result = await session.execute(stmt)
        free_plan = result.scalar_one_or_none()
        if not free_plan:
            free_plan = Plan(
                name="Free Plan",
                slug="free",
                description="Get started for free.",
                price_monthly=0,
                price_yearly=0,
                currency="USD",
                is_active=True,
            )
            session.add(free_plan)
            await session.flush()

            # Add features to Free Plan
            session.add(
                PlanFeature(
                    plan_id=free_plan.id,
                    feature_id=feature_objs["projects"].id,
                    enabled=True,
                    limit=1,
                )
            )
            session.add(
                PlanFeature(
                    plan_id=free_plan.id,
                    feature_id=feature_objs["ai-assist"].id,
                    enabled=False,
                    limit=0,
                )
            )

        # Create Pro Plan
        stmt = select(Plan).where(Plan.slug == "pro")
        result = await session.execute(stmt)
        pro_plan = result.scalar_one_or_none()
        if not pro_plan:
            pro_plan = Plan(
                name="Pro Plan",
                slug="pro",
                description="Unlock premium features and AI.",
                price_monthly=1500,
                price_yearly=15000,
                currency="USD",
                is_active=True,
            )
            session.add(pro_plan)
            await session.flush()

            # Add features to Pro Plan
            session.add(
                PlanFeature(
                    plan_id=pro_plan.id,
                    feature_id=feature_objs["projects"].id,
                    enabled=True,
                    limit=-1,
                )
            )
            session.add(
                PlanFeature(
                    plan_id=pro_plan.id,
                    feature_id=feature_objs["ai-assist"].id,
                    enabled=True,
                    limit=100,
                )
            )

        await session.commit()
        print("Billing data seeded successfully.")


if __name__ == "__main__":
    asyncio.run(seed())

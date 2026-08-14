import asyncio
from core.database import AsyncSessionLocal
from features.users.models import User
from features.organizations.models import Organization
from features.projects.models import Project
from features.entities.models import Entity, EntityType, EntityStatus, EntityPriority
from features.relationships.models import EntityRelationship, RelationshipType
from features.views.models import SavedView, LayoutType
from sqlalchemy import select


async def seed():
    async with AsyncSessionLocal() as session:
        stmt = select(User)
        user = (await session.execute(stmt)).scalars().first()
        if not user:
            print("No users found in the database. Please register a user first.")
            return

        print(f"Seeding data for user: {user.email}")

        org = await session.scalar(
            select(Organization).where(Organization.id == user.default_organization_id)
        )
        if not org:
            org = await session.scalar(select(Organization))
            if not org:
                org = Organization(name="Demo Org", slug="demo-org", created_by=user.id)
                session.add(org)
                await session.commit()
                await session.refresh(org)

        project = await session.scalar(
            select(Project).where(
                Project.created_by == user.id, Project.is_deleted == False
            )
        )
        if not project:
            print("No active project found for user! Creating a new demo project...")
            project = Project(
                name="Demo Digital Secretary Project",
                slug="demo-project",
                description="A project filled with demo data",
                org_id=org.id,
                created_by=user.id,
            )
            session.add(project)
            await session.commit()
            await session.refresh(project)
            print(f"Created demo project with ID: {project.id}")

        # Create entities
        e1 = Entity(
            project_id=project.id,
            title="Setup Infrastructure",
            type=EntityType.TASK.value,
            status=EntityStatus.IN_PROGRESS.value,
            priority=EntityPriority.HIGH.value,
            creator_id=user.id,
        )
        e2 = Entity(
            project_id=project.id,
            title="Write Tests",
            type=EntityType.TASK.value,
            status=EntityStatus.TODO.value,
            priority=EntityPriority.NONE.value,
            creator_id=user.id,
        )
        e3 = Entity(
            project_id=project.id,
            title="Deploy Application",
            type=EntityType.TASK.value,
            status=EntityStatus.TODO.value,
            priority=EntityPriority.URGENT.value,
            creator_id=user.id,
        )

        session.add_all([e1, e2, e3])
        await session.commit()
        await session.refresh(e1)
        await session.refresh(e2)
        await session.refresh(e3)

        # Create a relationship
        r1 = EntityRelationship(
            project_id=project.id,
            source_entity_id=e2.id,
            target_entity_id=e1.id,
            relationship_type=RelationshipType.DEPENDS_ON.value,
            created_by=user.id,
        )
        session.add(r1)

        # Create Views
        v1 = SavedView(
            project_id=project.id,
            name="All Entities (Table)",
            description="A table view of all entities",
            layout_type=LayoutType.TABLE.value,
            is_system=True,
            config={"columns": ["title", "type", "status", "priority", "created_at"]},
            creator_id=user.id,
        )
        v2 = SavedView(
            project_id=project.id,
            name="Task Board",
            description="Kanban board of tasks",
            layout_type=LayoutType.BOARD.value,
            is_system=True,
            config={"groupBy": "status"},
            creator_id=user.id,
        )
        session.add_all([v1, v2])

        try:
            await session.commit()
            print(f"Seeded entities and relationships for {user.email}")
        except Exception as e:
            print("Failed to add relationship:", e)


if __name__ == "__main__":
    asyncio.run(seed())

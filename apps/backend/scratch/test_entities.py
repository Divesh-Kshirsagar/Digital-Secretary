import asyncio
from core.database import async_session_maker
from features.entities.service import get_entities
from sqlalchemy import text


async def main():
    async with async_session_maker() as session:
        # get any project
        result = await session.execute(text("SELECT id FROM projects LIMIT 1"))
        project_id = result.scalar()
        if not project_id:
            print("No projects found!")
            return

        print(f"Testing for project_id: {project_id}")
        entities = await get_entities(session, project_id, None)
        print(f"Entities for project (no context): {len(entities)}")

        for e in entities:
            print(f"- {e.id}: {e.title} (context: {e.context_id})")


if __name__ == "__main__":
    asyncio.run(main())

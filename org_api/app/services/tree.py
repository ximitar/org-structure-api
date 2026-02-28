from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.department import Department

async def is_descendant(session: AsyncSession, node_id: int, possible_parent_id: int) -> bool:
    current = possible_parent_id
    while current is not None:
        if current == node_id:
            return True
        q = select(Department.parent_id).where(Department.id == current)
        current = (await session.execute(q)).scalar_one_or_none()
    return False
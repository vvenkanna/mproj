from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.pg.models.resource import Resource


async def get_floor_notes_for_unit(db: AsyncSession, unit_id):
    """
    Resolve floor notes for a given room / bed / seat.
    """
    res = await db.execute(
        select(Resource)
        .join(Resource, Resource.id == Resource.structure_id)
        .where(Resource.id == unit_id)
    )

    floor = res.scalar_one_or_none()
    if not floor:
        return ""

    return (floor.description_data or {}).get("notes", "")


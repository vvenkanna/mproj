"""
Resource Repository (PG Domain)

Responsibility:
- Perform database operations on the resources table
- Handle ONLY resource-related queries (beds, seats, etc.)
- NO business logic
- NO HTTP / FastAPI concepts

Used by:
- PgService (for bed counts)
- Later: setup UI, availability checks
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.pg.models.resource import Resource
from app.pg.models.structure import Structure


class ResourceRepository:
    """
    Repository for resources table.

    In PG domain:
    - Resource.type = "bed" represents a bed
    """

    # ---------------------------------------------------------
    # COUNT BEDS FOR A PROPERTY (PG)
    # ---------------------------------------------------------
    @staticmethod
    async def count_beds_for_property(
        db: AsyncSession,
        property_id,
    ) -> int:
        """
        Count total number of beds for a given property (PG).

        Logic:
        Property
          → Structures (floors / rooms)
              → Resources (beds)

        We count:
        - resources.type == "bed"
        - resources.deleted_at IS NULL
        - structures.deleted_at IS NULL

        Returns:
        - Integer bed count
        """

        stmt = (
            select(func.count(Resource.id))
            .join(
                Structure,
                Resource.structure_id == Structure.id,
            )
            .where(
                Structure.property_id == property_id,
                Resource.type == "bed",
                Resource.deleted_at.is_(None),
                Structure.deleted_at.is_(None),
            )
        )

        result = await db.execute(stmt)
        return result.scalar() or 0

    # ---------------------------------------------------------
    # LIST BEDS FOR A STRUCTURE (ROOM) – FUTURE USE
    # ---------------------------------------------------------
    @staticmethod
    async def list_beds_for_structure(
        db: AsyncSession,
        structure_id,
    ) -> list[Resource]:
        """
        List all beds under a specific structure (room).

        This will be used later for:
        - PG setup UI
        - Bed layout editor
        - Availability views
        """

        stmt = (
            select(Resource)
            .where(
                Resource.structure_id == structure_id,
                Resource.type == "bed",
                Resource.deleted_at.is_(None),
            )
            .order_by(Resource.identifier.asc())
        )

        result = await db.execute(stmt)
        return result.scalars().all()


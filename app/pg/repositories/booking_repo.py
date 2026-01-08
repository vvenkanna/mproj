"""
Booking Repository (PG Domain)

Responsibility:
- Perform database operations on the bookings table
- Calculate occupancy (used beds)
- NO business rules
- NO HTTP / FastAPI concepts

Used by:
- PgService (for occupied bed counts)
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.pg.models.booking import Booking
from app.pg.models.resource import Resource
from app.pg.models.structure import Structure
from app.pg.constants.booking_status import BookingStatus



class BookingRepository:
    """
    Repository for bookings table.

    In PG domain:
    - One CONFIRMED booking = one occupied bed
    """

    # ---------------------------------------------------------
    # COUNT ACTIVE BOOKINGS FOR A PROPERTY (PG)
    # ---------------------------------------------------------
    @staticmethod
    async def count_confirmed_bookings_for_property(
        db: AsyncSession,
        property_id,
    ) -> int:
        """
        Count number of ACTIVE bookings for a property (PG).

        Logic:
        Property
          → Structures
              → Resources (beds)
                  → Bookings (active)

        Conditions:
        - booking.status == "active"
        - booking.deleted_at IS NULL
        - resource.deleted_at IS NULL
        - structure.deleted_at IS NULL

        Returns:
        - Integer occupied bed count
        """


        stmt = (
    select(func.count(Booking.id))
    .join(
        Resource,
        Booking.resource_id == Resource.id,
    )
    .join(
        Structure,
        Resource.structure_id == Structure.id,
    )
    .where(
        Structure.property_id == property_id,
        Booking.status == BookingStatus.CONFIRMED,  # ✅ FIXED
        Booking.deleted_at.is_(None),
        Resource.deleted_at.is_(None),
        # ❌ DO NOT check Structure.deleted_at
    )
)
        result = await db.execute(stmt)
        return result.scalar() or 0

    # ---------------------------------------------------------
    # LIST ACTIVE BOOKINGS FOR A PROPERTY – FUTURE USE
    # ---------------------------------------------------------
    @staticmethod
    async def list_confirmed_for_property(
        db: AsyncSession,
        property_id,
    ) -> list[Booking]:
        """
        List all ACTIVE bookings for a property.

        This will be useful for:
        - PG manager dashboards
        - Occupancy screens
        - Reporting & exports
        """

        stmt = (
            select(Booking)
            .join(Resource, Booking.resource_id == Resource.id)
            .join(Structure, Resource.structure_id == Structure.id)
            .where(
                Structure.property_id == property_id,
                Booking.status == BookingStatus.CONFIRMED,
                Booking.deleted_at.is_(None),
            )
            .order_by(Booking.created_at.desc())
        )

        result = await db.execute(stmt)
        return result.scalars().all()


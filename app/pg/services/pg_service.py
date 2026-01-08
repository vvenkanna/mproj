"""
PG Service (Property Business Logic)

Responsibility:
- Create PGs (properties) under an organization
- List PGs with derived statistics (beds, occupancy)

This file:
- Contains BUSINESS RULES
- Coordinates multiple repositories
- Does NOT know about FastAPI or HTTP
"""

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.pg.repositories.property_repo import PropertyRepository
from app.pg.repositories.resource_repo import ResourceRepository
from app.pg.repositories.booking_repo import BookingRepository


class PgService:
    """
    Service layer for PG (Property) operations.
    """

    # ---------------------------------------------------------
    # CREATE PG (PROPERTY)
    # ---------------------------------------------------------
    @staticmethod
    async def create_pg(
        db: AsyncSession,
        organization,
        name: str,
    ) -> dict:
        """
        Create a PG (property) under an organization.

        Business rules:
        - Organization must exist
        - PG name must be unique per organization (optional rule)
        - PG is created WITHOUT floors, rooms, beds initially

        Returns:
        - Created PG info
        """

        # (Optional) Enforce unique PG name per org
        existing = await PropertyRepository.get_by_name(
            db=db,
            organization_id=organization.id,
            name=name,
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="PG with this name already exists",
            )

        pg = await PropertyRepository.create(
            db=db,
            organization_id=organization.id,
            name=name,
        )

        await db.commit()

        return {
            "id": pg.id,
            "name": pg.name,
        }

    # ---------------------------------------------------------
    # LIST PGs WITH STATS
    # ---------------------------------------------------------
    @staticmethod
    async def list_pgs(
        db: AsyncSession,
        organization,
    ) -> list[dict]:
        """
        List all PGs (properties) for an organization
        with derived bed statistics.

        Derived values:
        - total_beds
        -confirmed_beds 
        - vacant_beds

        These values are NOT stored in DB.
        They are calculated dynamically to avoid inconsistencies.
        """

        pgs = await PropertyRepository.list_by_organization(
            db=db,
            organization_id=organization.id,
        )

        response: list[dict] = []

        for pg in pgs:
            total_beds = await ResourceRepository.count_beds_for_property(
                db=db,
                property_id=pg.id,
            )


            confirmed_beds = await BookingRepository.count_confirmed_bookings_for_property(
            db=db, property_id=pg.id
            )

            vacant_beds = max(total_beds - confirmed_beds, 0)

            response.append(
                {
                    "id": pg.id,
                    "name": pg.name,
                    "total_beds": total_beds,
                    "confirmed_beds": confirmed_beds,
                    "vacant_beds": vacant_beds,
                }
            )

        return response


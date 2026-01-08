"""
Property Repository (PG Domain)

Responsibility:
- Perform ALL database operations on the properties table
- NO business rules
- NO HTTP / FastAPI logic
- NO cross-table joins beyond what is strictly necessary

Used by:
- PgService
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.pg.models.property import Property


class PropertyRepository:
    """
    Repository for Property model (PGs).

    Design rules:
    - Repository methods are small and predictable
    - One repository = one table
    """

    # ---------------------------------------------------------
    # GET PG BY NAME (OPTIONAL UNIQUENESS CHECK)
    # ---------------------------------------------------------
    @staticmethod
    async def get_by_name(
        db: AsyncSession,
        organization_id,
        name: str,
    ) -> Property | None:
        """
        Fetch a PG (property) by name within an organization.

        Used to enforce:
        - Unique PG names per organization (optional rule)

        Returns:
        - Property instance OR None
        """

        stmt = (
            select(Property)
            .where(
                Property.organization_id == organization_id,
                Property.name == name,
                Property.deleted_at.is_(None),
            )
        )

        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    # ---------------------------------------------------------
    # LIST ALL PGs FOR AN ORGANIZATION
    # ---------------------------------------------------------
    @staticmethod
    async def list_by_organization(
        db: AsyncSession,
        organization_id,
    ) -> list[Property]:
        """
        List all PGs (properties) belonging to an organization.

        Returns:
        - List of Property instances
        """

        stmt = (
            select(Property)
            .where(
                Property.organization_id == organization_id,
                Property.deleted_at.is_(None),
            )
            .order_by(Property.created_at.asc())
        )

        result = await db.execute(stmt)
        return result.scalars().all()

    # ---------------------------------------------------------
    # CREATE PG (PROPERTY)
    # ---------------------------------------------------------
    @staticmethod
    async def create(
        db: AsyncSession,
        organization_id,
        name: str,
    ) -> Property:
        """
        Create a new PG (property).

        Important:
        - This method does NOT commit
        - Caller (service layer) owns the transaction

        Returns:
        - Newly created Property instance
        """

        pg = Property(
            organization_id=organization_id,
            name=name,
        )

        db.add(pg)

        # Flush ensures pg.id is available immediately
        await db.flush()

        return pg


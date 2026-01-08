"""
Organization Repository (PG Domain)

Responsibility:
- Perform database operations on the organizations table
- NO business rules
- NO FastAPI / HTTP logic
- ONLY SQLAlchemy queries

Used by:
- OrganizationService
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.pg.models.organization import Organization


class OrganizationRepository:
    """
    Repository for Organization model.

    Golden rule:
    - One repository = one table (or closely related table)
    """

    # ---------------------------------------------------------
    # GET ORGANIZATION BY OWNER USER
    # ---------------------------------------------------------
    @staticmethod
    async def get_by_owner(
        db: AsyncSession,
        owner_user_id,
    ) -> Organization | None:
        """
        Fetch the organization owned by a given user.

        Business assumptions:
        - One user can own at most one organization
        - Soft-deleted organizations are ignored

        Returns:
        - Organization instance OR None
        """

        stmt = (
            select(Organization)
            .where(
                Organization.owner_user_id == owner_user_id,
                Organization.deleted_at.is_(None),
            )
        )

        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    # ---------------------------------------------------------
    # CREATE ORGANIZATION
    # ---------------------------------------------------------
    @staticmethod
    async def create(
        db: AsyncSession,
        name: str,
        org_type: str,
        owner_user_id,
    ) -> Organization:
        """
        Create a new organization row.

        Important:
        - This method does NOT commit
        - Caller (service) decides transaction boundaries

        Returns:
        - Newly created Organization instance
        """

        org = Organization(
            name=name,
            type=org_type,
            owner_user_id=owner_user_id,
        )

        db.add(org)

        # Flush so that org.id is available immediately
        await db.flush()

        return org


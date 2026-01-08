"""
Organization-User Repository (PG Domain)

Responsibility:
- Manage mappings between users and organizations
- Assign ERP-level roles (admin / manager / staff)

This repository:
- Touches ONLY the organization_users table
- Contains NO business rules
- Contains NO FastAPI or HTTP logic
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.pg.models.organization_user import OrganizationUser


class OrganizationUserRepository:
    """
    Repository for organization_users table.
    """

    # ---------------------------------------------------------
    # ASSIGN ADMIN ROLE TO USER
    # ---------------------------------------------------------
    @staticmethod
    async def assign_admin(
        db: AsyncSession,
        organization_id,
        user_id,
    ) -> OrganizationUser:
        """
        Assign ADMIN role to a user for an organization.

        Important notes:
        - This method does NOT check if mapping already exists
        - Caller (service) must enforce business rules
        - This method does NOT commit

        Returns:
        - Newly created OrganizationUser instance
        """

        mapping = OrganizationUser(
            organization_id=organization_id,
            user_id=user_id,
            role="admin",
        )

        db.add(mapping)

        # Flush ensures mapping.id is available if needed
        await db.flush()

        return mapping

    # ---------------------------------------------------------
    # GET USER ROLE IN ORGANIZATION
    # ---------------------------------------------------------
    @staticmethod
    async def get_role(
        db: AsyncSession,
        organization_id,
        user_id,
    ) -> str | None:
        """
        Get the ERP role of a user inside an organization.

        Returns:
        - "admin" / "manager" / "staff"
        - None if user is not part of the organization
        """

        stmt = (
            select(OrganizationUser.role)
            .where(
                OrganizationUser.organization_id == organization_id,
                OrganizationUser.user_id == user_id,
                OrganizationUser.deleted_at.is_(None),
            )
        )

        result = await db.execute(stmt)
        return result.scalar_one_or_none()


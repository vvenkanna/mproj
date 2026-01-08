"""
Service Repository (PG Domain)

Responsibility:
- Manage services enabled for an organization
- Touches ONLY the services table
- Does NOT contain business rules
- Does NOT know about HTTP or FastAPI

This repository enables the PG service automatically
when a new organization is created.
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.pg.models.service import Service


class ServiceRepository:
    """
    Repository for services table.
    """

    # ---------------------------------------------------------
    # ENABLE PG SERVICE FOR ORGANIZATION
    # ---------------------------------------------------------
    @staticmethod
    async def enable_pg_service(
        db: AsyncSession,
        organization_id,
        service_type,
    ) -> Service:
        """
        Enable PG service for an organization.

        Rules:
        - This method does NOT check for duplicates
        - Caller (service layer) ensures correctness
        - This method does NOT commit

        Returns:
        - Newly created Service instance
        """

        service = Service(
            organization_id=organization_id,
            type=service_type,
            name=str(service_type)+" Management",
            is_active=True,
        )

        db.add(service)

        # Flush ensures service.id is available immediately
        await db.flush()

        return service

    # ---------------------------------------------------------
    # GET SERVICE BY TYPE FOR ORGANIZATION
    # ---------------------------------------------------------
    @staticmethod
    async def get_by_type(
        db: AsyncSession,
        organization_id,
        service_type: str,
    ) -> Service | None:
        """
        Fetch a specific service enabled for an organization.

        Example:
        - service_type = "pg"
        - service_type = "library"

        Returns:
        - Service instance or None
        """

        stmt = (
            select(Service)
            .where(
                Service.organization_id == organization_id,
                Service.type == service_type,
                Service.deleted_at.is_(None),
            )
        )

        result = await db.execute(stmt)
        return result.scalar_one_or_none()


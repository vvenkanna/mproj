"""
Organization Service (PG Domain)

This service contains ALL business rules related to:
- Checking organization existence for a user
- Creating a PG organization (one-time)
- Resolving organization for a user

Rules enforced here:
- One user can own only ONE organization
- Organization type is always 'pg'
- Creator is auto-assigned as ADMIN
- PG service is auto-enabled for the organization

This file:
- Knows NOTHING about HTTP / FastAPI
- Raises domain-level exceptions only
- Works only with domain objects and DB session
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.pg.repositories.organization_repo import OrganizationRepository
from app.pg.repositories.organization_user_repo import OrganizationUserRepository
from app.pg.repositories.service_repo import ServiceRepository


# ------------------------------------------------------------------
# DOMAIN EXCEPTIONS
# ------------------------------------------------------------------

class OrganizationAlreadyExistsError(Exception):
    pass


class OrganizationNotFoundError(Exception):
    pass


# ------------------------------------------------------------------
# SERVICE
# ------------------------------------------------------------------

class OrganizationService:
    """
    Service layer for PG Organization logic.
    """

    # ---------------------------------------------------------
    # READ: CHECK ORGANIZATION FOR USER (API-friendly)
    # ---------------------------------------------------------
    @staticmethod
    async def check_for_user(
        db: AsyncSession,
        *,
        user,
    ) -> dict:
        """
        Check whether the given user already owns an organization.

        Read-only method, returns API-friendly response.
        """

        org = await OrganizationRepository.get_by_owner(
            db=db,
            owner_user_id=user.id,
        )

        if not org:
            return {"exists": False}

        return {
            "exists": True,
            "organization": {
                "id": org.id,
                "name": org.name,
                "type": org.type,
            },
        }

    # ---------------------------------------------------------
    # READ: REQUIRE ORGANIZATION FOR USER (STRICT)
    # ---------------------------------------------------------
    @staticmethod
    async def require_for_user(
        db: AsyncSession,
        *,
        user,
    ):
        """
        Return the organization for the given user.

        Used by internal flows (PG admin, dashboard, etc.)

        Raises:
        - OrganizationNotFoundError
        """

        # 1️⃣ Owner check
        org = await OrganizationRepository.get_by_owner(
            db=db,
            owner_user_id=user.id,
        )
        if org:
            return org

        # 2️⃣ Organization user mapping
        org_user = await OrganizationUserRepository.get_by_user(
            db=db,
            user_id=user.id,
        )
        if org_user:
            return org_user.organization

        raise OrganizationNotFoundError(
            "No organization found for this user"
        )

    # ---------------------------------------------------------
    # WRITE: CREATE PG ORGANIZATION
    # ---------------------------------------------------------
    @staticmethod
    async def create_pg_organization(
        db: AsyncSession,
        *,
        user,
        name: str,
        service_type:str,
    ):
        """
        Create a PG organization for the given user.

        Business rules enforced:
        1. User can create ONLY ONE organization
        2. Organization type is ALWAYS 'pg'
        3. User becomes ADMIN automatically
        4. PG service is enabled automatically

        Raises:
        - OrganizationAlreadyExistsError
        """

        # 1️⃣ Enforce single organization per user
        existing_org = await OrganizationRepository.get_by_owner(
            db=db,
            owner_user_id=user.id,
        )

        if existing_org:
            raise OrganizationAlreadyExistsError(
                "Organization already exists for this user"
            )

        # 2️⃣ Create organization
        org = await OrganizationRepository.create(
            db=db,
            name=name,
            org_type=service_type,
            owner_user_id=user.id,
        )

        # 3️⃣ Assign ADMIN role
        await OrganizationUserRepository.assign_admin(
            db=db,
            organization_id=org.id,
            user_id=user.id,
        )

        # 4️⃣ Enable PG service
        await ServiceRepository.enable_pg_service(
            db=db,
            organization_id=org.id,
            service_type=service_type,
        )

        # 5️⃣ Commit atomically
        await db.commit()

        return org


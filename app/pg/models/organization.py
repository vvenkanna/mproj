import uuid
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID, ENUM
from sqlalchemy.sql import func

from app.core.base import Base


# IMPORTANT:
# - name MUST match DB enum name
# - create_type=False because enum already exists in DB

OrganizationTypeEnum = ENUM(
    "pg",
    "library",
    "coworking",
    "society",
    "apartment",
    "hotel",
    "clinic",
    "appointment",
    name="organization_type",
    create_type=False,
)


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,  # DB also has default; this is fine
    )

    name = Column(String, nullable=False)

    # ✅ ENUM, not String
    type = Column(OrganizationTypeEnum, nullable=False)

    owner_user_id = Column(
        UUID(as_uuid=True),
        nullable=False,
    )

    is_active = Column(Boolean, nullable=False, default=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    deleted_at = Column(DateTime(timezone=True), nullable=True)


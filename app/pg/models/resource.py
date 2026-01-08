import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, ENUM, JSONB
from sqlalchemy.sql import func

from app.core.base import Base


# ---------------------------------------------------------
# ENUM: resource_type (already exists in DB)
# ---------------------------------------------------------
ResourceTypeEnum = ENUM(
    "bed",
    "seat",
    "house",
    "facility",
    name="resource_type",
    create_type=False,  # IMPORTANT: enum already exists
)


class Resource(Base):
    """
    Represents a bookable unit (bed / seat / etc.).

    This model is EXACTLY aligned with the `resources` table.
    """

    __tablename__ = "resources"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,  # DB also has default; safe
    )

    service_id = Column(
        UUID(as_uuid=True),
        ForeignKey("services.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Nullable in DB → must be nullable here
    structure_id = Column(
        UUID(as_uuid=True),
        ForeignKey("structures.id", ondelete="CASCADE"),
        nullable=True,
    )

    # ENUM (CRITICAL FIX)
    type = Column(ResourceTypeEnum, nullable=False)

    identifier = Column(String, nullable=False)

    # TEXT in DB (NOT enum)
    status = Column(String, nullable=True, default="available")

    # jsonb with default {}
    position = Column(JSONB, nullable=True, server_default="{}")

    # jsonb with default {}
    description_data = Column(JSONB, nullable=True, server_default="{}")
    display_identifier = Column(String, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),  # DB trigger also exists; harmless
    )

    deleted_at = Column(DateTime(timezone=True), nullable=True)


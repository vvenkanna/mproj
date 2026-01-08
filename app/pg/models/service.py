import uuid
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, ENUM
from sqlalchemy.sql import func

from app.core.base import Base


# IMPORTANT:
# - name MUST match the DB enum name exactly
# - create_type=False because enum already exists

ServiceTypeEnum = ENUM(
    "pg",                 # PG / Co-Living
    "library",            # Libraries / Study Rooms
    "coworking",          # Coworking Spaces
    "apartment",          # Apartment rentals
    "society",            # Housing societies
    "legal",              # Legal document drafting
    "rental",             # House / flat rental listings
    "appointment",        # Appointments (future / optional)
    "hotel",
    name="service_type",
    create_type=False,
)


class Service(Base):
    __tablename__ = "services"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )

    # ✅ ENUM mapping (FIX)
    type = Column(ServiceTypeEnum, nullable=False)

    name = Column(String, nullable=False)

    is_active = Column(Boolean, default=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    deleted_at = Column(DateTime(timezone=True), nullable=True)


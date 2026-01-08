import uuid
from sqlalchemy import Numeric,Column, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, ENUM
from sqlalchemy.sql import func

from app.core.base import Base


# ENUM MUST MATCH DB EXACTLY
BookingStatusEnum = ENUM(
    "pending",
    "confirmed",
    "cancelled",
    "completed",
    name="booking_status",
    create_type=False,  # enum already exists
)


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    resource_id = Column(
        UUID(as_uuid=True),
        ForeignKey("resources.id", ondelete="CASCADE"),
        nullable=False,
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    # ✅ ENUM (fixed)
    status = Column(BookingStatusEnum, nullable=False)

    start_time = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    # ✅ ADD THESE (DB ALREADY HAS THEM)
    committed_price = Column(Numeric(10, 2), nullable=False)
    committed_facilities = Column(JSON, nullable=True)


    pricing_snapshot = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)


import uuid
from sqlalchemy import Column, DateTime, ForeignKey, Numeric, Text
from sqlalchemy.dialects.postgresql import UUID, ENUM
from sqlalchemy.sql import func

from app.core.base import Base

PaymentStatusEnum = ENUM(
    "pending",
    "success",
    "failed",
    name="payment_status",
    create_type=False,
)

class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = {"extend_existing": True}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    booking_id = Column(
        UUID(as_uuid=True),
        ForeignKey("bookings.id", ondelete="CASCADE"),
        nullable=False,
    )

    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(Text, nullable=False, server_default="INR")
    provider = Column(Text, nullable=True)

    status = Column(PaymentStatusEnum, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    String,
    Boolean,
    DateTime,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.base import Base


class User(Base):
    __tablename__ = "users"

    # -------------------------------------------------
    # Primary key
    # -------------------------------------------------
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # -------------------------------------------------
    # Contact identity (business identity)
    # -------------------------------------------------
    email = Column(
        String(320),              # RFC 5321 max length
        nullable=True,
        unique=True,
        index=True,
    )

    phone = Column(
        String(20),
        nullable=True,
        unique=True,
        index=True,
    )

    email_verified = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    phone_verified = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    # -------------------------------------------------
    # Authorization & lifecycle
    # -------------------------------------------------
    role = Column(
        String(32),
        nullable=False,
        default="client",         # client | pg_admin | pg_manager | etc
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
    )

    onboarding_completed = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    # -------------------------------------------------
    # Audit & timestamps
    # -------------------------------------------------

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    deleted_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    # -------------------------------------------------
    # Relationships
    # -------------------------------------------------
    identities = relationship(
        "UserIdentity",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # -------------------------------------------------
    # Helpers
    # -------------------------------------------------
    def is_deleted(self) -> bool:
        return self.deleted_at is not None

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.base import Base


class UserIdentity(Base):
    __tablename__ = "user_identities"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # 🔗 FK to users table
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # 🔐 Authentication provider
    # Examples: "cognito", "google", "whatsapp"
    provider = Column(
        String(32),
        nullable=False,
    )

    # 🔑 Provider-specific unique ID
    # Cognito sub / Google sub / WhatsApp wa_id
    provider_user_id = Column(
        String(255),
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    # 🔁 ORM relationship back to User
    user = relationship(
        "User",
        back_populates="identities",
    )

    __table_args__ = (
        # 🔒 Ensure one identity per provider user
        UniqueConstraint(
            "provider",
            "provider_user_id",
            name="ux_user_identities_provider_provider_user_id",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<UserIdentity "
            f"provider={self.provider} "
            f"provider_user_id={self.provider_user_id}>"
        )


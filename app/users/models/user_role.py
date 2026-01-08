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


class UserRole(Base):
    __tablename__ = "user_roles"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # 🔗 User this role belongs to
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # 🔐 Role code (pg_admin, pg_manager, client, etc.)
    role_code = Column(
        String(32),
        nullable=False,
        index=True,
    )

    # 🧩 Optional resource scoping
    # Example:
    #   role_code="pg_manager"
    #   resource_type="pg"
    #   resource_id=<pg_id>
    resource_type = Column(
        String(32),
        nullable=True,
    )

    resource_id = Column(
        UUID(as_uuid=True),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    status = Column(
        String(16),
        nullable=False,
        default="pending",   # pending | approved | rejected
    )

    # 🔁 ORM relationship
    user = relationship(
        "User",
        backref="roles",
        passive_deletes=True,
    )

    __table_args__ = (
        # 🚫 Prevent duplicate role assignments
        UniqueConstraint(
            "user_id",
            "role_code",
            "resource_type",
            "resource_id",
            name="ux_user_roles_unique_assignment",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<UserRole "
            f"user_id={self.user_id} "
            f"role_code={self.role_code} "
            f"resource_type={self.resource_type} "
            f"resource_id={self.resource_id}>"
        )


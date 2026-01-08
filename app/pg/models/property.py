import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.core.base import Base


class Property(Base):
    """
    Represents a physical PG / Hostel property.

    Used for:
    - PG listing
    - Geo search
    - Semantic / AI-based search
    """

    __tablename__ = "properties"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )

    name = Column(String, nullable=False)

    address = Column(String, nullable=True)

    # Geo or map-based location (can evolve to PostGIS later)
    geo_location = Column(JSON, nullable=True)

    # 🔥 Semantic / descriptive data for search & AI
    # Examples: description, amenities, keywords, nearby landmarks
    description_data = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)


from sqlalchemy import Column, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector

from app.core.base import Base


class EntityEmbedding(Base):
    __tablename__ = "entity_embeddings"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),  # ✅ FIX
    )

    entity_type = Column(Text, nullable=False)
    entity_id = Column(UUID(as_uuid=True), nullable=False)

    scope = Column(Text, nullable=False)
    embedding = Column(Vector(1536), nullable=False)
    content_hash = Column(Text, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "entity_type",
            "entity_id",
            "scope",
            "content_hash",
            name="uq_entity_embedding_dedup",
        ),
    )


from sqlalchemy import Column, ForeignKey, Text,DateTime,text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.types import Enum as PgEnum
from sqlalchemy.orm import relationship

from app.core.base import Base
from app.pg.models.enums import StructureLevel


class Structure(Base):
    __tablename__ = "structures"

    id = Column(UUID(as_uuid=True), primary_key=True,server_default=text("gen_random_uuid()"),)
    property_id = Column(UUID(as_uuid=True), nullable=False)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("structures.id"))

    level = Column(
        PgEnum(
            StructureLevel,
            name="structure_level",
            create_type=False,   # enum already exists in DB
        ),
        nullable=False,
    )

    name = Column(Text, nullable=False)
    position = Column(JSONB, default=dict)
    description_data = Column(JSONB, default=dict)

    created_at = Column(DateTime(timezone=True))
    deleted_at = Column(DateTime(timezone=True))

    parent = relationship("Structure", remote_side=[id])


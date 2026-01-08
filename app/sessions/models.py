from sqlalchemy import Column, DateTime, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID,INET
from sqlalchemy.sql import func
from sqlalchemy.orm import declarative_base
import uuid
from app.core.base import Base
#Base = declarative_base()

class RefreshToken(Base):
    __tablename__ = "auth_refresh_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    token_hash = Column(Text, unique=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    revoked_at = Column(DateTime)
    issued_at = Column(DateTime, server_default=func.now())
    user_agent = Column(Text)
    ip_address = Column(INET)


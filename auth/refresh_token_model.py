# Importing the Base model for creating a DB model
from database.database import Base

# Importing the required modules from libraries
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String, DateTime, ForeignKey, func
from datetime import datetime


# Database model for `refresh_token` table
class RefreshToken(Base):
    __tablename__ = "refresh_token"   # table name

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key = True,
        index = True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete = "CASCADE"),
        nullable = False,
        index = True
    )

    token_hash: Mapped[str] = mapped_column(
        String(64),
        unique = True,
        nullable = False,
        index = True
    )

    family_id: Mapped[str] = mapped_column(
        String(36),
        nullable = False,
        index = True
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        nullable = False
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone = True),
        nullable = True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        server_default = func.now(),
        nullable = False
    )

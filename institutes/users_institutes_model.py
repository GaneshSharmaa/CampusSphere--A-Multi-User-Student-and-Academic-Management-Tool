# Importing the Base model for creating a DB model
from database.database import Base

# Importing the required modules
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, String, Integer, Boolean, DateTime, Uuid, func, UniqueConstraint
from datetime import datetime
from uuid import uuid4, UUID
from typing import TYPE_CHECKING

# TYPE_CHECKING for preventing circular imports
if TYPE_CHECKING:
    from users.models import User
    from institutes.institute_model import Institute
    from faculties.models import Faculty


# Database model for 'user_institute_membership' table
class Membership(Base):
    __tablename__ = "users_institutes_membership"  # table name

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "institute_id",
            name = "uq_user_institute"
        ),   # constraint for unique 'user_id' & 'institute_id'
    )

    id: Mapped[int] = mapped_column(
        primary_key = True,
        index = True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable = False,
        index = True
    )

    institute_id: Mapped[UUID] = mapped_column(
        ForeignKey("institutes.id"),
        nullable = False,
        index = True
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable = False,
        index = True
    )

    is_accepted: Mapped[bool] = mapped_column(
        Boolean,
        default = False,
        nullable = False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default = True,
        nullable = False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        server_default = func.timezone("Asia/Kolkata", func.now()),
        nullable = False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        server_default = func.timezone("Asia/Kolkata", func.now()),
        onupdate = func.timezone("Asia/Kolkata", func.now()),
        nullable = False
    )

''' What's next:
- Move this membership model to the institute, and decide the new file structure.
- 'users', 'institutes', 'users_institutes_membership' tables are sorted, proceed further from here.
'''

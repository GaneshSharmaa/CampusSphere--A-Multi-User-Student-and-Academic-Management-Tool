# Importing the Base model for creating a DB model
from database.database import Base

# Importing the StatusEnum
from faculties.status_enum import StatusEnum

# Importing the required modules
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, String, Text, DateTime, Date, func
from sqlalchemy import Enum as SQLEnum
from datetime import datetime, date
from typing import TYPE_CHECKING

# TYPE_CHECKING for preventing circular imports
if TYPE_CHECKING:
    from roles.models import Role
    from departments.models import Department
    from users.models import User
    from institutes.institute_model import Institute
    from salary.models import Salary
    from schedules.models import Schedule
    from institutes.users_institutes_model import Membership


# Database model for 'faculties' table
class Faculty(Base):
    __tablename__ = "faculty"   # table name

    id: Mapped[int] = mapped_column(
        primary_key = True,
        index = True,
    )

    membership_id: Mapped[int] = mapped_column(
        ForeignKey("users_institutes_membership.id"),
        nullable = False
    )

    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id"),
        nullable = False
    )

    designation: Mapped[int] = mapped_column(
        String(50),
        nullable = False
    )

    qualification: Mapped[str] = mapped_column(
        String(255),
        nullable = False
    )

    employment_type: Mapped[str] = mapped_column(
        String(255),
        nullable = False
    )

    joining_date: Mapped[date] = mapped_column(
        Date,
        nullable = False
    )

    address: Mapped[str] = mapped_column(
        Text,
        nullable = False
    )

    status: Mapped[StatusEnum] = mapped_column(
        SQLEnum(StatusEnum),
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

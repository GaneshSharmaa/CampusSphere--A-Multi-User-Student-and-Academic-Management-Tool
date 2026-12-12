# Importing the Base model for creating a DB model
from database.database import Base

# Importing the StatusEnum
from students.status_enum import StatusEnum

# Importing the required modules
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String, Text, Integer, Date, DateTime, func, CheckConstraint, UniqueConstraint
from sqlalchemy import Enum as SQLEnum
from datetime import datetime, date
from typing import TYPE_CHECKING

# TYPE_CHECKING for preventing circular imports
if TYPE_CHECKING:
    from users.models import User
    from departments.models import Department
    from institutes.institute_model import Institute
    from programs.models import Program
    from marks.models import Mark
    from attendance.models import Attendance
    from fees.models import Fee


# Database model for 'students' table
class Student(Base):
    __tablename__ = "students"   # table name

    __table_args__ = (
        UniqueConstraint("membership_id", "roll_no", name = "uq_membership_roll_no"),
    )

    id: Mapped[int] = mapped_column(
        primary_key = True,
        index = True
    )

    membership_id: Mapped[int] = mapped_column(
        ForeignKey("users_institutes_membership.id"),
        nullable = False
    )

    roll_no: Mapped[int] = mapped_column(
        nullable = False,
        index = True
    )

    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id"),
        nullable = False
    )

    date_of_admission: Mapped[date] = mapped_column(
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

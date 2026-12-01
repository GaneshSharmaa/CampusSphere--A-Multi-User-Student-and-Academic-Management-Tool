# Importing the Base model for creating a DB model
from database.database import Base

# Importing the required modules
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String, Text, DateTime, func
from datetime import datetime
from typing import TYPE_CHECKING

# TYPE_CHECKING for preventing circular imports
if TYPE_CHECKING:
    from departments.models import Department
    from students.models import Student
    from faculties.models import Faculty
    from institutes.users_institutes_model import Membership
    from roles.models import Role
    from programs.models import Program
    from subjects.models import Subject


# Database model for 'institutes' table
class Institute(Base):
    __tablename__ = "institutes"  # table name

    id: Mapped[int] = mapped_column(
        primary_key = True,
        index = True
    )
    
    institute_code: Mapped[str] = mapped_column(
        String(6),
        index = True,
        nullable = False,
        unique = True
    )
    
    institute_name: Mapped[str] = mapped_column(
        Text,
        index = True,
        nullable = False
    )

    institute_type: Mapped[str] = mapped_column(
        String(40),
        nullable = False
    )

    institute_email: Mapped[str] = mapped_column(
        String(255),
        unique = True,
        index = True,
        nullable = False
    )

    institute_phone: Mapped[str] = mapped_column(
        String(15),
        index = True,
        nullable = False
    )

    website_url: Mapped[str] = mapped_column(
        String(100),
        nullable = True
    )

    established_in: Mapped[int] = mapped_column(
        Integer(6),
        nullable = True
    )

    address_line_1: Mapped[str] = mapped_column(
        String(150),
        nullable = False,
        index = True
    )

    address_line_2: Mapped[str] = mapped_column(
        String(150),
        nullable = False,
        index = True
    )

    city: Mapped[str] = mapped_column(
        String(150),
        nullable = False,
        index = True
    )

    state: Mapped[str] = mapped_column(
        String(150),
        nullable = False
    )

    country: Mapped[str] = mapped_column(
        String(150),
        nullable = False
    )

    zip_code: Mapped[str] = mapped_column(
        String(10),
        nullable = False,
        index = True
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

# Importing the Base model for creating a DB model
from database.database import Base

# Importing the SexEnum
from users.sex_enum import SexEnum

# Importing the required modules from libraries
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime, Date, Boolean, func
from sqlalchemy import Enum as SQLEnum
from datetime import datetime, date
from typing import TYPE_CHECKING

# TYPE_CHECKING for preventing circular imports
if TYPE_CHECKING:
    from students.models import Student
    from institutes.institute_model import Institute
    from institutes.users_institutes_model import Membership
    from faculties.models import Faculty


# Database model for 'users' table
class User(Base):
    __tablename__ = "users"   # table name

    id: Mapped[int] = mapped_column(
        primary_key = True
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable = False
    )

    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable = False
    )
    
    email: Mapped[str] = mapped_column(
        String(255),
        unique = True,
        index = True,
        nullable = False
    )
    
    phone: Mapped[str] = mapped_column(
        String(15),
        index = True,
        nullable = False,
        unique = True
    )
    
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable = False
    )

    profile_picture_url: Mapped[str] = mapped_column(
        String(255),
        nullable = True
    )

    dob: Mapped[date] = mapped_column(
        Date,
        nullable = False
    )

    sex: Mapped[SexEnum] = mapped_column(
        SQLEnum(SexEnum),
        nullable = False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable = False,
        default = True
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

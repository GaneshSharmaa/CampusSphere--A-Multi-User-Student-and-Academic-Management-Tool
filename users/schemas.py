# Importing the required modules
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from datetime import date
import re

# Importing the sex enum
from users.sex_enum import SexEnum

# Schema for creating a user via registration
class UserCreate(BaseModel):
    first_name: str = Field(min_length = 1, max_length = 100)
    last_name: str = Field(min_length = 1, max_length = 100)
    email: EmailStr
    phone: str = Field(min_length = 10, max_length = 13)
    password: str = Field(min_length = 8, max_length = 128)
    dob: date
    sex: SexEnum

    # First and last name validation using Pydantic validation
    @field_validator("first_name", "last_name")
    @classmethod
    def strip_names(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Name cannot be blank.")
        return cleaned

    # Email validation using Pydantic
    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    # Phone validation using Pydantic
    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: str) -> str:
        return re.sub(r"[\s\-()]", "", value.strip())

    # Password validation right using Pydantic validation
    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not re.search(r"[A-Z]", value):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not re.search(r"[a-z]", value):
            raise ValueError("Password must contain at least one lowercase letter.")
        if not re.search(r"\d", value):
            raise ValueError("Password must contain at least one digit.")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-\\/\[\];'`~+=]", value):
            raise ValueError("Password must contain at least one special character.")
        return value

# schema for response model - user response
class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    dob: date
    sex: SexEnum
    is_active: bool

    model_config = ConfigDict(from_attributes = True)

# schema for request validation - user login
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Schema for query parameter
class UserQueryParams(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    phone: str | None = None
    dob: date | None = None
    sex: SexEnum | None = None
    is_active: bool | None = None

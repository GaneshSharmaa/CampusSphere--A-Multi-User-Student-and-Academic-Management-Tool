# Importing the required modules
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

# Importing the modules for password hashing, verification
from auth.hashing import hash_password, verify_and_update_password, verify_dummy_password

# Importing the database models and validation schemas
from users.models import User
from users.schemas import UserCreate, UserQueryParams


# 
async def register_user(db: AsyncSession, user_data: UserCreate) -> User:
    """Create a new user account with normalized identifiers and hashed password."""

    existing = await db.scalar(
        select(User).where(
            (User.email == user_data.email) | (User.phone == user_data.phone)
        )
    )

    if existing is not None:
        detail = (
            "User with this email already exists!"
            if existing.email == user_data.email
            else "User with this phone already exists!"
        )

        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail = detail
        )

    new_user = User(
        first_name = user_data.first_name,
        last_name = user_data.last_name,
        email = user_data.email,
        phone = user_data.phone,
        hashed_password = await hash_password(user_data.password),
        dob = user_data.dob,
        sex = user_data.sex
    )

    db.add(new_user)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail = "User with this email or phone already exists!"
        )

    await db.refresh(new_user)
    return new_user


# 
async def authenticate_user(db: AsyncSession, email: str, password: str) -> User:
    """Verify user credentials in constant time and upgrade old hashes if needed."""

    invalid_credentials_exception = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail = "Invalid credentials.",
        headers = {"WWW-Authenticate": "Bearer"}
    )

    normalized_email = email.strip().lower()

    user = await db.scalar(
        select(User).where(User.email == normalized_email)
    )

    if user is None:
        await verify_dummy_password(password)
        raise invalid_credentials_exception

    verified, updated_hash = await verify_and_update_password(
        password, user.hashed_password
    )

    if not verified or not user.is_active:
        raise invalid_credentials_exception

    if updated_hash is not None:
        user.hashed_password = updated_hash
        await db.commit()

    return user


# 
async def search_users(db: AsyncSession, query_params: UserQueryParams) -> list[User]:
    """Search users using optional filter parameters."""

    statement = select(User)

    if query_params.first_name:
        statement = statement.where(User.first_name.ilike(f"%{query_params.first_name}%"))
    if query_params.last_name:
        statement = statement.where(User.last_name.ilike(f"%{query_params.last_name}%"))
    if query_params.email:
        statement = statement.where(User.email.ilike(f"%{query_params.email}%"))
    if query_params.phone:
        statement = statement.where(User.phone.ilike(f"%{query_params.phone}%"))
    if query_params.dob is not None:
        statement = statement.where(User.dob == query_params.dob)
    if query_params.sex is not None:
        statement = statement.where(User.sex == query_params.sex)
    if query_params.is_active is not None:
        statement = statement.where(User.is_active == query_params.is_active)

    result = await db.scalars(statement.limit(50))
    return list(result.all())

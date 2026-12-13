# Importing the required modules
from dotenv import load_dotenv
from os import getenv
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

# Importing the 'User' and 'RefreshToken' database models
from users.models import User
from auth.refresh_token_model import RefreshToken

# Load the environment variables
load_dotenv()

# Refresh token expiry days
REFRESH_TOKEN_EXPIRE_DAYS = int(getenv("REFRESH_TOKEN_EXPIRE_DAYS"))


# Function for generating a new refresh token via secrets
def generate_refresh_token() -> str:
    """Generate a 64-characters long cryptographically secure random refresh token."""
    
    return secrets.token_urlsafe(64)   # 64-characters long cryptographic text


# Function to hash the newly generated refresh token for storing it in DB
def hash_refresh_token(raw_token: str) -> str:
    """Hash a raw refresh token with SHA-256 for safe DB storage."""
    
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()   # hashed using SHA256


# Function to create refresh token and then storing it into the DB
async def create_refresh_token(
    db: AsyncSession,
    user_id: int,
    family_id: str | None = None
) -> str:
    """Create and store a new hashed refresh token, returning the raw token."""
    
    raw_token = generate_refresh_token()  # generate raw refresh token
    now = datetime.now(timezone.utc)      # current timestamp

    # Creating a database record for refresh token
    record = RefreshToken(
        user_id = user_id,
        token_hash = hash_refresh_token(raw_token),
        family_id = family_id or str(uuid4()),
        expires_at = now + timedelta(days = REFRESH_TOKEN_EXPIRE_DAYS),
    )

    db.add(record)
    await db.commit()
    return raw_token


# Function to rotate refresh token, revoke the older one, and also detect theft
async def rotate_refresh_token(
    db: AsyncSession,
    raw_token: str,
) -> tuple[User, str]:
    """A refresh-token is successfully used, then revoke it and issue a new refresh
    token. This also detects reuse of revoked token and theft of revoked token."""

    invalid_token_exception = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail = "Invalid or expired refresh token.",
        headers = {"WWW-Authenticate": "Bearer"},
    )

    # Hashing the refresh token sent by the frontend
    token_hash = hash_refresh_token(raw_token)

    # Retrieving the existing refresh token from the DB sent by the frontend
    record = await db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()   # locks the DB row while the transaction is running
    )

    if record is None:
        raise invalid_token_exception

    now = datetime.now(timezone.utc)

    # Reuse detected: an already-revoked token was presented again
    # Revoke the entire token family to force re-authentication
    if record.revoked_at is not None:
        await db.execute(
            update(RefreshToken).where(
                RefreshToken.family_id == record.family_id,
                RefreshToken.revoked_at.is_(None)
            ).values(revoked_at = now)
        )

        await db.commit()
        raise invalid_token_exception

    # Token expired
    if record.expires_at <= now:
        record.revoked_at = now
        await db.commit()
        raise invalid_token_exception

    # Verify the user still exists and is active
    user = await db.scalar(select(User).where(
        User.id == record.user_id
    ))

    if user is None or not user.is_active:
        record.revoked_at = now
        await db.commit()
        raise invalid_token_exception

    # Revoke current token and issue its replacement in the same family
    record.revoked_at = now
    new_raw_token = await create_refresh_token(
        db = db,
        user_id = user.id,
        family_id = record.family_id
    )

    return user, new_raw_token


# Function to revoke a refresh token (for using when logging out)
async def revoke_refresh_token(db: AsyncSession, raw_token: str) -> None:
    """Revoke a single refresh token (used on logout)."""

    token_hash = hash_refresh_token(raw_token)
    now = datetime.now(timezone.utc)

    await db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at = now)
    )

    await db.commit()

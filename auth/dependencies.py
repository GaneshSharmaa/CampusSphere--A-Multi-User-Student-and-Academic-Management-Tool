# Importing local module
from auth.jwt import verify_access_token
from database.dependencies import get_db
from users.models import User
from institutes.users_institutes_model import Membership

# Importing the required module
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from fastapi import Depends, Header, HTTPException, status
from typing import Annotated
from fastapi.security import OAuth2PasswordBearer

oauth2scheme = OAuth2PasswordBearer(tokenUrl = "user/login")


# Function to get current user using token
async def get_current_user(
    db: Annotated[AsyncSession, Depends(get_db)],
    token: Annotated[str, Depends(oauth2scheme)]
) -> User:
    credential_exception = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail = "Could not validate credentials.",
        headers = {"WWW-Authenticate": "Bearer"}
    )
    
    # Verifying the access token and getting the payload
    payload = verify_access_token(token)

    # Safely converting the `sub` (user ID) to int
    try:
        user_id = int(payload.get("sub"))
    except (KeyError, ValueError, TypeError):
        raise credential_exception

    # Querying the database if user exists
    user = await db.scalar(
        select(User).where(User.id == user_id)
    )

    # Rejecting missing or deactivated users
    if user is None or not user.is_active:
        raise credential_exception

    return user


# Creating a dependency for getting the membership of the user (using Headers)
async def get_current_user_institute_membership(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    institute_id: Annotated[int, Header(alias = "X-Institute-ID")]
) -> Membership:
    membership = await db.scalar(
        select(Membership)
        .options(selectinload(Membership.role))
        .where(
            Membership.user_id == current_user.id,
            Membership.institute_id == institute_id
        )
    )

    if membership is None:
        raise HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail = "Not authorized."
        )

    return membership


'''
# Creating a dependency for getting the membership of the user (using JWT)
async def get_user_membership(
    db: Annotated[AsyncSession, Depends(get_db)],
    token: Annotated[str, Depends(oauth2scheme)],
    current_user: Annotated[User, Depends(get_current_user)]
) -> Membership:
    payload = verify_access_token(token)

    institute_id = int(payload["institute_id"])

    membership = await db.scalar(
        select(Membership).where(
            Membership.user_id == current_user.id,
            Membership.institute_id == institute_id
        )
    )

    if membership is None:
        raise HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail = "Not authorized."
        )

    return membership
'''

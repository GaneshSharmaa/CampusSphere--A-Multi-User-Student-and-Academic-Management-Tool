# Importing the required modules
from os import getenv
from typing import Annotated
from fastapi import APIRouter, Cookie, Depends, HTTPException, Query, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# Importing the database dependencies
from database.dependencies import get_db

# Importing the database models
from users.models import User
from institutes.institute_model import Institute
from institutes.users_institutes_model import Membership

# Importing the schemas
from users.schemas import UserCreate, UserResponse, UserQueryParams
from auth.schemas import Token, InstituteSummary

# Importing the service methods
from users.service import authenticate_user, register_user, search_users

# Importing authentication and authorization modules
from auth.hashing import hash_password, verify_and_update_password
from auth.jwt import create_access_token
from auth.dependencies import get_current_user
from auth.refresh_tokens import REFRESH_TOKEN_EXPIRE_DAYS, create_refresh_token, revoke_refresh_token, rotate_refresh_token

router = APIRouter()

REFRESH_COOKIE_NAME = "refresh_token"
COOKIE_SECURE = getenv("ENVIRONMENT", "development").lower() == "production"


# Storing the refresh token in the browser cookie
def _set_refresh_cookie(response: Response, refresh_token: str) -> None:
    response.set_cookie(
        key = REFRESH_COOKIE_NAME,
        value = refresh_token,
        httponly = True,
        secure = COOKIE_SECURE,
        samesite = "lax",
        path = "/user",
        max_age = REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    )


# Clearing the refresh token in the browser cookie
def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key = REFRESH_COOKIE_NAME,
        httponly = True,
        secure = COOKIE_SECURE,
        samesite = "lax",
        path = "/user"
    )


# ------ REGISTER ROUTE - CREATING NEW USER ------
@router.post("/register", response_model = UserResponse, status_code = status.HTTP_201_CREATED)
async def create_new_user(
    user: UserCreate,
    db: Annotated[AsyncSession, Depends(get_db)]
):
    return await register_user(db, user)


# ------- LOGIN ROUTE - AUTHENTICATING USERS -------
@router.post("/login", response_model = Token)
async def login(
    response: Response,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)]
):
    user = await authenticate_user(db, form_data.username, form_data.password)

    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = await create_refresh_token(db, user.id)

    _set_refresh_cookie(response, refresh_token)
    response.headers["Cache-Control"] = "no-store"

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# --------- REFRESH ROUTE - ROTATIING TOKENS ---------
@router.post("/refresh", response_model = Token)
async def refresh_access_token(
    response: Response,
    db: Annotated[AsyncSession, Depends(get_db)],
    refresh_token: Annotated[str | None, Cookie(alias = REFRESH_COOKIE_NAME)] = None
):
    if not refresh_token:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Refresh token missing.",
            headers = {"WWW-Authenticate": "Bearer"}
        )

    user, new_refresh_token = await rotate_refresh_token(db, refresh_token)
    new_access_token = create_refresh_token({"sub": str(user.id)})

    _set_refresh_cookie(response, new_refresh_token)
    response.headers["Cache-Control"] = "no-store"

    return {
        "access_token": new_access_token,
        "token_type": "bearer"
    }


# -------- LOGOUT ROUTE - REVOKING REFRESH TOKEN --------
@router.post("/logout", status_code = status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response,
    db: Annotated[AsyncSession, Depends(get_db)],
    refresh_token: Annotated[str | None, Cookie(alias = REFRESH_COOKIE_NAME)] = None
):
    if refresh_token:
        await revoke_refresh_token(db, refresh_token)

    _clear_refresh_cookie(response)


# ---------- GET USER ROUTE ----------
@router.get("/me", response_model = UserResponse)
async def my_profile(
    current_user: Annotated[User, Depends(get_current_user)]
):
    return current_user


# ------------ Getting the list of all institutes ------------
@router.get("/me/institutes", response_model = list[InstituteSummary])
async def get_all_institutes(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)]
):
    memberships = await db.scalars(
        select(Institute).join(Membership).where(
            Membership.user_id == current_user.id
        )
    )

    return memberships.all()


# -------- GET USER ROUTE (QUERY PARAMETER) --------
@router.get("/search", response_model = list[UserResponse])
async def get_user_info(
    user: Annotated[UserQueryParams, Query()],
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)]
):
    return await search_users(db, user)


'''
# -------- SELECT AN ACTIVE INSTITUTE (using JWT) --------
@router.post("/me/active-institute", response_model = Token)
async def active_institute(
    institute_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)]
):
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

    new_token = create_access_token(
        data = {
            "sub": str(current_user.id),
            "institute_id": str(institute_id)
        }
    )

    return {
        "access_token": new_token,
        "token_type": "bearer"
    }
'''

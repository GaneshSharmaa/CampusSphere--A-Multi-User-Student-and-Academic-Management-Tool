# Importing required modules
import jwt
from jwt import InvalidTokenError
from fastapi import HTTPException, status
from os import getenv
from dotenv import load_dotenv
from datetime import UTC, datetime, timedelta, timezone
from uuid import uuid4
from fastapi.security import OAuth2PasswordBearer

# Load and setting up environment variables
load_dotenv()

# Constants
SECRET_KEY = getenv("SECRET_KEY")
ACCESS_TOKEN_EXPIRE_MIN = getenv("ACCESS_TOKEN_EXPIRE_MIN")
ALGORITHM = getenv("ALGORITHM")
JWT_ISSUER = getenv("JWT_ISSUER")
JWT_AUDIENCE = getenv("JWT_AUDIENCE")

# Checking if `SECRET_KEY` is empty or not
if SECRET_KEY is None:
    raise ValueError("The secret key is not available.")

# Function to create an access token
def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MIN)

    # Details to encode in JWT
    """type for token type, iss for issuer, aud for audience, iat for issued at, nbf for not before, jti for unique token ID, exp for expiration."""
    to_encode.update({
        "type": "access",
        "iat": now,
        "nbf": now,
        "exp": expire,
        "jti": str(uuid4()),
        "iss": JWT_ISSUER,
        "aud": JWT_AUDIENCE,
    })

    jwt_string = jwt.encode(
        payload = to_encode,
        key = SECRET_KEY,
        algorithm = ALGORITHM
    )

    return jwt_string

# Function to verify the access_token
def verify_access_token(token: str) -> dict:
    credentials_exception = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail = "Couldn't validate credentials.",
        headers = {"WWW-Authenticate": "Bearer"}
    )
    
    try:
        payload = jwt.decode(
            jwt = token,
            key = SECRET_KEY,
            algorithms = [ALGORITHM],
            issuer = JWT_ISSUER,
            audience = JWT_AUDIENCE,
            options = {"require": ["exp", "sub", "iat", "type"]}
        )

        if payload.get("sub") is None or payload.get("type") != "access":
            raise credentials_exception

        return payload

    except InvalidTokenError:
        raise credentials_exception

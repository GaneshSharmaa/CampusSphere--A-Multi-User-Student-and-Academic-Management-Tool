import asyncio

from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

MAX_PASSWORD_LENGTH = 128

password_hash_instance = PasswordHash.recommended()
DUMMY_HASH: str = password_hash_instance.hash("dummy-constant-time-secret")


async def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2id off the event loop."""
    if not password or len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError(f"Password must be between 1 and {MAX_PASSWORD_LENGTH} characters.")
    return await asyncio.to_thread(password_hash_instance.hash, password)


async def verify_and_update_password(
    password: str,
    hashed_password: str,
) -> tuple[bool, str | None]:
    """Verify a password and return an upgraded hash if Argon2 settings changed."""
    if not password or not hashed_password or len(password) > MAX_PASSWORD_LENGTH:
        return False, None
    try:
        return await asyncio.to_thread(
            password_hash_instance.verify_and_update, password, hashed_password
        )
    except UnknownHashError:
        return False, None


async def verify_dummy_password(password: str) -> None:
    """Burn constant Argon2id time when no matching user exists."""
    await verify_and_update_password(password, DUMMY_HASH)

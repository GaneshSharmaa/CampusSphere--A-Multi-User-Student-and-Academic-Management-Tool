# Importing the required modules
import asyncio
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

# Defining the max password length
MAX_PASSWORD_LENGTH = 128

# Creating the password hashing instance
password_hash_instance = PasswordHash.recommended()

# Hashing the dummy password
DUMMY_HASH: str = password_hash_instance.hash("dummy-constant-time-secret")


# Function for hashing the password
async def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2id off the event loop."""

    if not password or len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError(f"Password must be between 1 and {MAX_PASSWORD_LENGTH} characters.")

    return await asyncio.to_thread(password_hash_instance.hash, password)


# Function to verify and update the hashed password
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


# Function to verify the dummy password
async def verify_dummy_password(password: str) -> None:
    """Burn constant Argon2id time when no matching user exists."""

    await verify_and_update_password(password, DUMMY_HASH)

# ----------------- Some notes -----------------
# The dummy password is added because, if the user or an attacker submits a credentials,
# and if there is a user with that email, then the database takes about 50 ms to then,
# check if the password given for that email is correct or not.
# 
# And, if the user or attacker then submits a credential with a email that doesn't exists,
# in our database then, it returns invalid response in 2 ms.
# 
# This time difference tells the attacker that a particular email exists or not.

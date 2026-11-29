# Importing the required modules from the packages
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from dotenv import load_dotenv
from os import getenv

# Loading the env file & getting the database URL from it
load_dotenv()
DATABASE_URL = getenv("DATABASE_URL")

if DATABASE_URL is None:
    raise ValueError("DATABASE_URL is not set.")

# Creating a database connection pool
engine = create_async_engine(
    DATABASE_URL,
    echo = False,         # prevents SQLAlchemy to print every SQL-query to terminal
    pool_pre_ping = True  # checks if the DB connection is still alive before using it
)

# Creates a new DB session for every API request using the same connection pool
SessionLocal = async_sessionmaker(
    bind = engine,    # connects session to the engine
    expire_on_commit = False,  # prevents SQLAlchemy from wiping objects after commit()
    autoflush = False   # prevents SQLAlchemy to commit changes to the DB untill db.commit()
)

# Creating a base class, so every DB model inherits this, so SQLAlchemy could track all the tables
class Base(DeclarativeBase):
    pass

# Importing the Base model & DB session
from database.database import SessionLocal

# Asynchronous generator function for creating database session
async def get_db():
    async with SessionLocal() as db:   # opens fresh new DB session for each API request
        yield db     # pause the DB & hands the DB session to the API endpoint, after response, resumes right from here

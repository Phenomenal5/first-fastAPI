# Database connection setup: engine, sessions, and the get_db dependency.
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from .config import settings

# Build the connection URL from .env values.
# URL.create escapes special characters in the password (like # or @) for us.
SQLALCHEMY_DATABASE_URL = URL.create(
    "postgresql+psycopg2",
    username=settings.database_username,
    password=settings.database_password,
    host=settings.database_hostname,
    port=settings.database_port,
    database=settings.database_name,
)

# Engine is responsible for establishing the connection
engine = create_engine(SQLALCHEMY_DATABASE_URL)


# Factory for sessions. autocommit=False means nothing is saved until db.commit().
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Parent class for every model in models.py; Alembic reads the tables from Base.metadata
Base = declarative_base()

# Dependency: gives each request its own session and always closes it afterwards.
# Code before `yield` runs before the route, `finally` runs after it (even on errors).
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

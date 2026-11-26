# Import Generator to describe the sesion dependency's return type
from collections.abc import Generator

# Import Session to represent a SQLAlchemy database session
from sqlalchemy.orm import Session

# Import sessionmaker from the database configuration
from sqlalchemy.orm import sessionmaker

#  Import database engine
from database import engine


# Create session factory connected to PostgreSQL
# Each call to SessionLocal() creates a new database session
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Define a dependency that provides a database session
def get_db() -> Generator[Session, None, None]:

    # Create a new database session
    db = SessionLocal()

    try:
        # Provide session to the fastapi endpoint
        yield db

    finally:
        # Always close the session after request finishes
        db.close()    
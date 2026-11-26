
# Import uuid4 to generate a unique identifier for each test execution.
from uuid import uuid4

# Import sessionmaker to create database sessions.
from sqlalchemy.orm import sessionmaker

# Import the database engine.
from database import engine

# Import the create_student function.
from crud import create_student


# Create a session factory connected to PostgreSQL.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Open a database session.
with SessionLocal() as db:

    # Generate a unique email address for this execution.
    unique_email = f"david_{uuid4().hex[:8]}@example.com"
    
    # Create one test student.
    student = create_student(
        db=db,
        full_name="David Wilson",
        email=unique_email
    )

    # Display the generated student ID.
    print("Created student ID:", student.id)

    # Display the student's name.
    print("Student name:", student.full_name)

    # Display the student's email.
    print("Student email:", student.email)

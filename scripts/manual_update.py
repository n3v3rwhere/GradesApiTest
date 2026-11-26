
# Import sessionmaker to create database sessions.
from sqlalchemy.orm import sessionmaker

# Import the database engine.
from database import engine

from crud import update_student

# Create a session factory.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Open a database session.
with SessionLocal() as db:

    # Update the student's email using the current CRUD function.
    student = update_student(
        db=db,
        student_id=18,
        email="david.wilson@example.com"
)

    # Display the result.
    if student:
        print("Student updated successfully.")
        print("ID:", student.id)
        print("Name:", student.full_name)
        print("New email:", student.email)
    else:
        print("Student not found.")

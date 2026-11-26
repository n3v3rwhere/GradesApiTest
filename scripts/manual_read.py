
# Import sessionmaker to create database sessions.
from sqlalchemy.orm import sessionmaker

# Import the database engine.
from database import engine

# Import the READ functions.
from crud import get_student_by_id, get_all_students


# Create a session factory.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Open a database session.
with SessionLocal() as db:

    # Retrieve the student whose ID is 18
    student = get_student_by_id(db, 18)

    # Display the individual student.
    print("--- Student by ID ---")

    if student:
        print("ID:", student.id)
        print("Name:", student.full_name)
        print("Email:", student.email)
    else:
        print("Student not found.")

    # Retrieve all students.
    students = get_all_students(db)

    # Display every student.
    print("\n--- All Students ---")

    for student in students:
        print(
            "ID:", student.id,
            "| Name:", student.full_name,
            "| Email:", student.email
        )

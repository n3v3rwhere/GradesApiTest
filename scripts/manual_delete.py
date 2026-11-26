
# Import sessionmaker to create database sessions.
from sqlalchemy.orm import sessionmaker

# Import the database engine.
from database import engine

# Import the DELETE and READ functions.
from crud import delete_student, get_student_by_id


# Create a session factory.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Open a database session.
with SessionLocal() as db:

    # Delete David Wilson, whose ID is 4.
    deleted_student = delete_student(
        db=db,
        student_id=18
    )

    # Display the deletion result.
    if deleted_student:
        print("Student deleted successfully.")
        print("Deleted ID:", deleted_student.id)
        print("Deleted name:", deleted_student.full_name)
    else:
        print("Student not found.")

    # Verify that the student no longer exists.
    remaining_student = get_student_by_id(db, 18)

    # Display the verification result.
    if remaining_student is None:
        print("Verification successful: student no longer exists.")
    else:
        print("Verification failed: student still exists.")

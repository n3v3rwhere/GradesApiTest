
# Import the SQLAlchemy session factory and database engine.
from sqlalchemy.orm import sessionmaker

# Import the database engine created in database.py.
from database import engine

# Import the ORM models.
from models import Student, Course, Grade


# Create a session factory.
# Each Session instance will use our PostgreSQL engine.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Open a database session.
with SessionLocal() as session:

    # Retrieve all students from the students table.
    students = session.query(Student).all()

    # Retrieve all courses from the courses table.
    courses = session.query(Course).all()

    # Retrieve all grades from the grades table.
    grades = session.query(Grade).all()

    # Display the number of records retrieved.
    print("Students:", len(students))
    print("Courses:", len(courses))
    print("Grades:", len(grades))

    # Display each student's name and email.
    print("\n--- Students ---")
    for student in students:
        print(student.full_name, student.email)

    # Display each course and its credit value.
    print("\n--- Courses ---")
    for course in courses:
        print(course.course_name, course.credits)

    # Display each grade and its associated student/course IDs.
    print("\n--- Grades ---")
    for grade in grades:
        print(
            "Student ID:", grade.student_id,
            "| Course ID:", grade.course_id,
            "| Grade:", grade.grade
        )

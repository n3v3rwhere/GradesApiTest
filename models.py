# Import Column to define individual database table columns
from sqlalchemy import Column

# Import SQL data types and func for database-side SQL functions
from sqlalchemy import Integer, String, Date, Float, func

# Import ForeignKey to define relationships between database tables
from sqlalchemy import ForeignKey

# Import CheckConstraint to enforce numeric values
from sqlalchemy import CheckConstraint

# Import UniqueConstraint to enforce unique column combinations
from sqlalchemy import UniqueConstraint

# Import relationship to connect related ORM models
from sqlalchemy.orm import relationship

# Import Base, the parent class for all your ORM models
from database import Base


# Define the Student model, which represents the students table
class Student(Base):
    
    # Specifie the actual PostgreSQL table name
    __tablename__ = "students"

    # Define constraints that apply to the students table.
    __table_args__ = (
    # Prevent two students from having the same email address.
    UniqueConstraint("email", name="unique_student_email"),
    )

    # Define primary key column
    id = Column(Integer, primary_key=True, index=True)

    # Store the student's full name; NNull values are not allowed
    full_name = Column(String, nullable=False)

    # Store the student's email; null values are not allowed.
    email = Column(String, nullable=False)

    # Store the student's date of birth; this field is optional
    date_of_birth = Column(Date, nullable=True)

    # Store the enrollment date.
    # If no date is provided, PostgreSQL automatically uses the current date.
    enrollment_date = Column(
        Date,
        nullable=True,
        server_default=func.current_date()
    )

    # Define relationship to the student's grades
    # back_populates - connects the two sides of each ORM relationship
    grades = relationship("Grade", back_populates="student")


# Define the Course model, which represents the course table
class Course(Base):

    # Specify the actual PostgreSQL table name
    __tablename__ = "courses"

    # Define constraints that apply to the course table
    __table_args__ = (
        # Require the number of credits to be greater than zero
        CheckConstraint("credits > 0", name="check_course_credits_positive"),
    )

    # Define the primary key column
    id = Column(Integer, primary_key=True, index=True)

    # Store the course name; null values are not allowed
    course_name = Column(String, nullable=False)

    # Store mentor's name; null values are not allowed
    mentor_name = Column(String, nullable=False)

    # Store number of credits; null values are not allowed
    credits = Column(Integer, nullable=False)

    # Define relatonship to the grades for this course
    grades = relationship("Grade", back_populates="course")


# Define Grade model, which represents the grades table
class Grade(Base):

    # Specifie the actual table name
    __tablename__ = "grades"

    # Define constraints that apply to the grades table
    __table_args__ = (
        # Require grades to be between zero and 100
        CheckConstraint("grade >=0 AND grade <= 100", name="check_grade_range"),

        # Prevent duplicate grades for the same student and course
        UniqueConstraint("student_id", "course_id", name="unique_student_course"),
    )

    # Define primary key column
    id = Column(Integer, primary_key=True, index=True)

    # Reference the id of the student who recieved this grade
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)

    # Reference the id of the course assosiated with this grade
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)

    # Store the grade as a floting-point number
    grade = Column(Float, nullable=False)

    # Connect the grade to its corresponding student
    student = relationship("Student", back_populates="grades")

    # Connect the grade its corresponding course
    course = relationship("Course", back_populates="grades")

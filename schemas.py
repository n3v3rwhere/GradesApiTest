# Import date to represent calendar dates
from datetime import date

# Import Pydantic tools for defining schemas, validation, and field aliases.
from pydantic import AliasChoices, BaseModel, EmailStr, Field

# Define the schema used when creating a new student.
class StudentCreate(BaseModel):

    # Require the student's full name.
    full_name: str

    # Require a valid email address.
    email: EmailStr

    # Accept birth_date from the API.
    # Also accept date_of_birth for compatibility with the existing model.
    # Internally, Python continues to use the name date_of_birth.
    date_of_birth: date | None = Field(
        default=None,
        validation_alias=AliasChoices("birth_date", "date_of_birth")
    )


# Define the schema used when updating an existing student.
class StudentUpdate(BaseModel):

    # Allow updating the student's full name independently.
    full_name: str | None = None

    # Allow updating the student's email independently.
    email: EmailStr | None = None

    # Allow updating the date of birth independently.
    # Accept both API and existing internal field names.
    date_of_birth: date | None = Field(
        default=None,
        validation_alias=AliasChoices("birth_date", "date_of_birth")
    )


# Define the schema used when returning student information.
class StudentResponse(BaseModel):

    # Read the ORM attribute id but return it as student_id in JSON.
    id: int = Field(serialization_alias="student_id")

    # Return the student's full name.
    full_name: str

    # Return the student's email address.
    email: EmailStr

    # Read date_of_birth from the ORM model.
    # Return it as birth_date in the API response.
    date_of_birth: date | None = Field(
        validation_alias=AliasChoices("date_of_birth", "birth_date"),
        serialization_alias="birth_date"
    )

    # Return the student's enrollment date.
    enrollment_date: date | None

    # Allow Pydantic to read values directly from SQLAlchemy objects.
    model_config = {
        "from_attributes": True
    }

# Define the schema used when creating a new course.
class CourseCreate(BaseModel):

    # Require the course name.
    course_name: str

    # Accept instructor_name from the API.
    # Also accept mentor_name for compatibility with the existing model.
    # Internally, Python continues to use mentor_name.
    mentor_name: str = Field(
        validation_alias=AliasChoices("instructor_name", "mentor_name")
    )

    # Require at least one credit.
    credits: int = Field(gt=0)


# Define the schema used when updating an existing course.
class CourseUpdate(BaseModel):

    # Allow updating the course name independently.
    course_name: str | None = None

    # Allow updating the instructor's name independently.
    # Accept both API and existing internal field names.
    mentor_name: str | None = Field(
        default=None,
        validation_alias=AliasChoices("instructor_name", "mentor_name")
    )

    # Allow updating credits independently.
    # If provided, the value must be greater than zero.
    credits: int | None = Field(default=None, gt=0)


# Define the schema used when returning course information.
class CourseResponse(BaseModel):

    # Read the ORM attribute id but return it as course_id in JSON.
    id: int = Field(serialization_alias="course_id")

    # Return the course name.
    course_name: str

    # Read mentor_name from the ORM model.
    # Return it as instructor_name in the API response.
    mentor_name: str = Field(
        validation_alias=AliasChoices("mentor_name", "instructor_name"),
        serialization_alias="instructor_name"
    )

    # Return the number of credits.
    credits: int

    # Allow Pydantic to read values directly from SQLAlchemy objects.
    model_config = {
        "from_attributes": True
    }


# Define the schema for creating a new grade 
class GradeCreate(BaseModel):

    # Identify the student recieving the grade
    student_id: int

    # Identify the course assosiated with the grade
    course_id: int

    # Require the grade to be between 0 and 100, inclusive.
    # Reject NaN and infinite floating-point values.
    grade: float = Field(ge=0, le=100, allow_inf_nan=False)


# Define the schema for updating an existing grade
class GradeUpdate(BaseModel):

    # Require the grade to be between 0 and 100, inclusive.
    # Reject NaN and infinite floating-point values.
    grade: float = Field(ge=0, le=100, allow_inf_nan=False)


# Define the schema used when returning grade information.
class GradeResponse(BaseModel):

    # Read the ORM attribute id but return it as grade_id in JSON.
    id: int = Field(serialization_alias="grade_id")

    # Return the ID of the student receiving this grade.
    student_id: int

    # Return the ID of the associated course.
    course_id: int

    # Return the numeric grade.
    grade: float

    # Allow Pydantic to read values directly from SQLAlchemy objects.
    model_config = {
        "from_attributes": True
    }



# Define the response schema for student average reports.
class StudentAverageResponse(BaseModel):
    # Unique identifier of the student.
    student_id: int

    # Full name of the student.
    full_name: str

    # Average grade across the student's courses.
    average_grade: float

    # Number of courses for which the student has grades.
    courses_taken: int


# Define the response schema for course average reports.
class CourseAverageResponse(BaseModel):
    # Unique identifier of the course.
    course_id: int

    # Name of the course.
    course_name: str

    # Average grade received by students in this course.
    average_grade: float

    # Number of students who have a grade in this course.
    students_graded: int

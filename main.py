# Import IntegrityError to handle database constraint violations
from sqlalchemy.exc import IntegrityError

# Import FastAPI components, including HTTPException for proper HTTP errors.
from fastapi import FastAPI, Depends, HTTPException, Query

# Import Session to work with the SQLAlchemy database session
from sqlalchemy.orm import Session

# Import database session dependency
from dependencies import get_db

# Import CRUD functions for database operations.
import crud

# Import Pydantic schemas used to validate API requests and responses.
from schemas import (
    StudentCreate, 
    StudentUpdate, 
    StudentResponse, 
    CourseCreate, 
    CourseUpdate, 
    CourseResponse,
    GradeCreate,
    GradeUpdate,
    GradeResponse,
    StudentAverageResponse,
    CourseAverageResponse
)

# Create the FastAPI application instance
# this will be responsible for handling HTTP requests
app = FastAPI(
    title="Grades API",
    description="A REST API for managing students, courses and grades",
    version="1.0.0"
)


# Define root endpoint
# GET request to "/" will execute this function
@app.get("/")
def home():

    # Return a JSON response to the client
    return {
        "message": "Welcome to Grades API",
        "status": "API is running"
    }



# Define an endpoint that retrieves students with pagination and optional name filtering.
@app.get(
    "/students",
    response_model=list[StudentResponse]
)
def get_students(
    # Skip the requested number of records.
    # FastAPI rejects negative values with HTTP 422.
    skip: int = Query(default=0, ge=0),

    # Return between 1 and 100 student records.
    # FastAPI rejects values outside this range with HTTP 422.
    limit: int = Query(default=10, ge=1, le=100),

    # Optionally filter students by a part of their full name.
    # None means that no name filter is applied.
    name: str | None = None,

    # Obtain a database session through the FastAPI dependency.
    db: Session = Depends(get_db)
):
    # Retrieve students through the CRUD layer.
    # Pass pagination and optional name filtering parameters.
    students = crud.get_all_students(
        db=db,
        skip=skip,
        limit=limit,
        name=name
    )

    # Return the filtered and paginated student records.
    return students



# Define an endpoint that retrieves one student by ID.
@app.get(
    "/students/{student_id}",
    response_model=StudentResponse
)
def get_student(
    # Receive the student ID from the URL path.
    student_id: int,

    # Obtain a database session through the FastAPI dependency.
    db: Session = Depends(get_db)
):
    # Retrieve the student through the CRUD layer.
    student = crud.get_student_by_id(
        db=db,
        student_id=student_id
    )

    # Check whether the requested student exists.
    if student is None:
        # Return HTTP 404 if the student was not found.
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Return the student as JSON.
    return student



# Define an endpoint that retrieves all grades for a specific student.
@app.get(
    "/students/{student_id}/grades",
    response_model=list[GradeResponse]
)
def get_student_grades(
    # Receive the student ID from the URL.
    student_id: int,

    # Obtain a database session through the FastAPI dependency.
    db: Session = Depends(get_db)
):
    # Check whether the requested student exists.
    student = crud.get_student_by_id(
        db=db,
        student_id=student_id
    )

    # Return HTTP 404 if the student does not exist.
    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Retrieve all grades belonging to the existing student.
    grades = crud.get_grades_by_student(
        db=db,
        student_id=student_id
    )

    # Return the grades as a JSON array.
    return grades




# Define an endpoint that creates a new student
# POST requests to "/students" execute this function
@app.post(
    "/students",
    response_model=StudentResponse,
    status_code=201
)
def create_student(

    # Recieve and validate the JSON request body using StudentCreate
    student_data: StudentCreate,

    # Inject a SQLAlchemy database session
    db: Session = Depends(get_db)
):

        # Attempt to create the student through the CRUD layer.
    try:
        # Pass the database session and validated student data.
        new_student = crud.create_student(
            db=db,
            full_name=student_data.full_name,
            email=student_data.email,
            date_of_birth=student_data.date_of_birth
        )

    # Catch database integrity errors and store the exception details.
    except IntegrityError as exc:

        # Extract the name of the PostgreSQL constraint that failed.
        constraint_name = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None
        )

        # Handle a duplicate student email specifically.
        if constraint_name == "unique_student_email":

            # Return HTTP 409 Conflict with a precise error message.
            raise HTTPException(
                status_code=409,
                detail="A student with this email already exists"
            )

        # Handle any other unexpected integrity constraint violation.
        raise HTTPException(
            status_code=409,
            detail="Student violates a database constraint"
        )    

    # Return the newly created student as JSON
    return new_student



# Define an endpoint that partially updates an existing student.
# PATCH requests to "/students/{student_id}" execute this function.
@app.patch(
    "/students/{student_id}",
    response_model=StudentResponse
)
def update_student(

    # Receive the student ID from the URL.
    student_id: int,

    # Receive and validate the fields provided for the update.
    student_data: StudentUpdate,

    # Inject the SQLAlchemy database session.
    db: Session = Depends(get_db)
):
    # Extract only the fields explicitly provided by the client.
    # Fields omitted from the request will not be modified.
    update_data = student_data.model_dump(exclude_unset=True)

    # Check that the request contains at least one field to update.
    if not update_data:
        raise HTTPException(
            status_code=422,
            detail="At least one field must be provided"
        )

    # Attempt to update the student through the CRUD layer.
    try:
        # Pass the provided fields to the CRUD function.
        student = crud.update_student(
            db=db,
            student_id=student_id,
            **update_data
        )

    # Handle database integrity constraint violations.
    except IntegrityError as exc:

        # Extract the name of the PostgreSQL constraint that failed.
        constraint_name = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None
        )

        # Handle duplicate student email addresses specifically.
        if constraint_name == "unique_student_email":
            raise HTTPException(
                status_code=409,
                detail="A student with this email already exists"
            )

        # Handle other database integrity constraint violations.
        raise HTTPException(
            status_code=409,
            detail="Student violates a database constraint"
        )

    # Check whether the requested student exists.
    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Return the updated student to FastAPI for serialization.
    return student



        

# Define an endpoint that deletes an existing student 
# DELETE requests to "/students/{student_id}"
@app.delete(
        "/students/{student_id}",
        status_code=204,
        response_model=None
)
def delete_student(

    # Recieve the student id from the URL
    student_id: int,

    #Inject a SQLAlchemy database session
    db: Session = Depends(get_db)
):

        # Attempt to delete the student through the CRUD layer.
    try:
        # Pass the database session and requested student ID.
        student = crud.delete_student(
            db=db,
            student_id=student_id
        )

    # Handle database integrity constraint violations.
    except IntegrityError:
        # Return HTTP 409 when related records prevent deletion.
        raise HTTPException(
            status_code=409,
            detail="Cannot delete student because related records exist"
        )

    # Check whether the requested student exists.
    if student is None:
        # Return HTTP 404 if the student was not found.
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Return no response body because HTTP 204 means No Content.
    return None


# Define an endpoint for retrieving all courses
# using CourseResponse to validate and serialize each returned course
@app.get(
    "/courses",
    response_model=list[CourseResponse]
)

def get_courses(

    # Skip this many records before returning results; negative values are rejected with HTTP 422
    skip: int = Query(default=0, ge=0),

    # Return between 1 and 100 records; invalid values are rejected with HTTP 422 
    limit: int = Query(default=10, ge=1, le=100),

    # Inject database session for this request
    db: Session = Depends(get_db)
):


    # Retrieve paginated courses through the CRUD layer.
    courses = crud.get_all_courses(
        db=db,
        skip=skip,
        limit=limit
    )

    # Return the paginated course records
    return courses
    

# Define an endpoint for retrieving ine course by its id
# using CourseResponse to validate and serialize the returned course
@app.get(
    "/courses/{course_id}",
    response_model=CourseResponse
)

def get_course(

    # Recieve the corse id from URL path
    course_id: int,

    # Inject a database session for this request
    db: Session = Depends(get_db)
):

    # Retrieve the course through the CRUD layer.
    course = crud.get_course_by_id(
        db=db,
        course_id=course_id
    )

    # Check whether the requested course exists
    if course is None:

        # Return HTTP 404 when the course doesn't exists
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    # return the course to fastapi for response serialization
    return course


# Define an endpoint for creating a new course
# return HTTP 201 to indicate successfull resource creation
@app.post(
    "/courses",
    response_model=CourseResponse,
    status_code=201
)

def create_course(

    # Recieve and validate the course data from request body
    course_data: CourseCreate,

    # Inject a database session for this request
    db: Session = Depends(get_db)
):

    # Attempt to create the course through the CRUD layer.
    try:
        # Pass the database session and validated course information.
        new_course = crud.create_course(
            db=db,
            course_name=course_data.course_name,
            mentor_name=course_data.mentor_name,
            credits=course_data.credits
        )

    # Handle database integrity constraint violations.
    except IntegrityError as exc:

        # Extract the name of the PostgreSQL constraint that failed.
        constraint_name = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None
        )

        # Handle invalid course credits specifically.
        if constraint_name == "check_course_credits_positive":

            # Return HTTP 409 Conflict.
            raise HTTPException(
                status_code=409,
                detail="Course credits must be greater than zero"
            )

        # Handle other database integrity constraint violations.
        raise HTTPException(
            status_code=409,
            detail="Course violates a database constraint"
        )
    # Return the newly created course.
    return new_course

    


# Define an endpoint that partially updates an existing course.
# PATCH requests to "/courses/{course_id}" execute this function.
@app.patch(
    "/courses/{course_id}",
    response_model=CourseResponse
)
def update_course(

    # Receive the course ID from the URL path.
    course_id: int,

    # Receive and validate the fields provided for the update.
    course_data: CourseUpdate,

    # Inject a database session for this request.
    db: Session = Depends(get_db)
):
    # Extract only the fields explicitly provided by the client.
    update_data = course_data.model_dump(exclude_unset=True)

    # Reject an empty update request.
    if not update_data:
        raise HTTPException(
            status_code=422,
            detail="At least one field must be provided"
        )

    # Attempt to update the course through the CRUD layer.
    try:
        # Pass only the provided fields to the CRUD function.
        course = crud.update_course(
            db=db,
            course_id=course_id,
            **update_data
        )

    # Handle database integrity constraint violations.
    except IntegrityError as exc:

        # Extract the name of the PostgreSQL constraint that failed.
        constraint_name = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None
        )

        # Handle invalid course credits specifically.
        if constraint_name == "check_course_credits_positive":
            raise HTTPException(
                status_code=409,
                detail="Course credits must be greater than zero"
            )

        # Handle other database integrity constraint violations.
        raise HTTPException(
            status_code=409,
            detail="Course violates a database constraint"
        )

    # Check whether the requested course exists.
    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    # Return the updated course for serialization.
    return course




# Define an endpoint dor deleting an existing course 
# Return HTTP 204 to indicate successful deletion without a response body
@app.delete(
    "/courses/{course_id}",
    status_code=204,
    response_model=None
)

def delete_course(

    # Reieve the sourse id from the url path
    course_id: int,

    # Inject a database session for this request
    db: Session = Depends(get_db)
):

    # Attempt to delete the course through the CRUD layer.
    try:
        # Pass the database session and requested course ID.
        course = crud.delete_course(
            db=db,
            course_id=course_id
        )

    # Handle database integrity constraint violations.
    except IntegrityError:
        # Return HTTP 409 when related records prevent deletion.
        raise HTTPException(
            status_code=409,
            detail="Cannot delete course because related records exist"
        )

    # Check whether the requested course exists.
    if course is None:
        # Return HTTP 404 if the course was not found.
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    # Return no response body because HTTP 204 means No Content.
    return None


# Define an endpoint for crreating a new grade
# Return HTTP 201 when grade is successesfully created
@app.post(
    "/grades",
    response_model=GradeResponse,
    status_code=201
)

def create_grade(

    # Recieve the validated grade info from the requested body
    grade_data: GradeCreate,

    # Recieve a database session through fastapi dependency injection
    db: Session = Depends(get_db)
):

    # Check whether the specified student exists through the CRUD layer.
    student = crud.get_student_by_id(
        db=db,
        student_id=grade_data.student_id
    )

    # Return HTTP 400 if the referenced student does not exist.
    if student is None:
        raise HTTPException(
            status_code=400,
            detail="Student not found"
        )

    # Check whether the specified course exists through the CRUD layer.
    course = crud.get_course_by_id(
        db=db,
        course_id=grade_data.course_id
    )

    # Return HTTP 400 if the course does not exist.
    if course is None:
        raise HTTPException(
            status_code=400,
            detail="Course not found"
        )


    # Attempt to create the grade through the CRUD layer.
    try:
        # Pass the database session and validated grade information.
        new_grade = crud.create_grade(
            db=db,
            student_id=grade_data.student_id,
            course_id=grade_data.course_id,
            grade=grade_data.grade
        )

    # Handle database integrity constraint violations.
    except IntegrityError as exc:

        # Extract the name of the PostgreSQL constraint that failed.
        constraint_name = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None
        )

        # Handle duplicate student-course combinations specifically.
        if constraint_name == "unique_student_course":

            # Return HTTP 409 Conflict.
            raise HTTPException(
                status_code=409,
                detail="A grade already exists for this student in this course"
            )

        # Handle grades outside the permitted database range.
        if constraint_name == "check_grade_range":

            # Return HTTP 409 Conflict.
            raise HTTPException(
                status_code=409,
                detail="Grade must be between 0 and 100"
            )

        # Handle other database integrity constraint violations.
        raise HTTPException(
            status_code=409,
            detail="Grade violates a database constraint"
        )

    # Return the newly created grade to FastAPI.
    return new_grade


# Define an endpoint for retrieving all grades
# return list of GradeResponse objects
@app.get(
    "/grades",
    response_model=list[GradeResponse]
)
def get_all_grades(

    # Skip this many records before returning results
    skip: int = Query(default=0, ge=0),

    # Return at most this many grade records
    limit: int = Query(default=10, ge=1, le=100),

    # Inject a database session for this request
    db: Session = Depends(get_db)
):


    # Retrieve paginated grades through the CRUD layer.
    grades = crud.get_all_grades(
        db=db,
        skip=skip,
        limit=limit
    )

    # Return the paginated grade records
    return grades

# Define an endpoint for retrieving one grade by its id
# Return a GradeResponse object
@app.get(
    "/grades/{grade_id}",
    response_model=GradeResponse
)
def get_grade(

    # Recieve the grade id from the url path
    grade_id: int,

    # Reieve a database session through fastapi dependency injection
    db: Session = Depends(get_db)
):

    # Retrieve the grade through the CRUD layer.
    grade = crud.get_grade_by_id(
        db=db,
        grade_id=grade_id
    )


    # Check whether the requested grade exists
    if grade is None:

        # Return HTTP 404 if no matching grade was found
        raise HTTPException(
            status_code=404,
            detail="Grade not found"
        )

    # Return the matchig grade to fastapi
    return grade



# Define an endpoint for partially updating an existing grade.
# PATCH requests to "/grades/{grade_id}" execute this function.
@app.patch(
    "/grades/{grade_id}",
    response_model=GradeResponse
)
def update_grade(

    # Receive the grade ID from the URL path.
    grade_id: int,

    # Receive and validate the new grade value.
    grade_data: GradeUpdate,

    # Inject a database session through FastAPI dependency injection.
    db: Session = Depends(get_db)
):
    # Attempt to update the grade through the CRUD layer.
    try:
        # Pass the database session, grade ID, and new grade value.
        grade = crud.update_grade(
            db=db,
            grade_id=grade_id,
            new_grade=grade_data.grade
        )

    # Handle database integrity constraint violations.
    except IntegrityError as exc:

        # Extract the name of the PostgreSQL constraint that failed.
        constraint_name = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None
        )

        # Handle invalid grade values specifically.
        if constraint_name == "check_grade_range":
            raise HTTPException(
                status_code=409,
                detail="Grade must be between 0 and 100"
            )

        # Handle other database integrity constraint violations.
        raise HTTPException(
            status_code=409,
            detail="Grade violates a database constraint"
        )

    # Check whether the requested grade exists.
    if grade is None:
        raise HTTPException(
            status_code=404,
            detail="Grade not found"
        )

    # Return the updated grade for serialization.
    return grade



# Define an endpoint for deleting an existing grade
# Return HTTP 204 when deletion succeeds
@app.delete(
    "/grades/{grade_id}",
    status_code=204,
    response_model=None
)
def delete_grade(

    # Recieve the grade id from the url path
    grade_id: int,

    # Recieve a database session through fastapi dependency injection
    db: Session = Depends(get_db)
):

    # Attempt to delete the grade through the CRUD layer.
    grade = crud.delete_grade(
        db=db,
        grade_id=grade_id
    )

    # Check whether the requested grade exists.
    if grade is None:
        # Return HTTP 404 if the grade was not found.
        raise HTTPException(
            status_code=404,
            detail="Grade not found"
        )

    # Return no response body because HTTP 204 means No Content.
    return None



# Define an endpoint that returns average grades for all students.
@app.get(
    "/reports/student-averages",
    response_model=list[StudentAverageResponse]
)
def get_student_average_report(
    # Inject a database session for this request.
    db: Session = Depends(get_db)
):
    # Execute the SQL aggregate query from the CRUD layer.
    results = crud.get_student_averages(db=db)

    # Return the report rows as JSON.
    return results



# Define an endpoint that returns average grades for all courses.
@app.get(
    "/reports/course-averages",
    response_model=list[CourseAverageResponse]
)
def get_course_average_report(
    # Inject a database session for this request.
    db: Session = Depends(get_db)
):
    # Execute the SQL aggregate query from the CRUD layer.
    results = crud.get_course_averages(db=db)

    # Return the report rows as JSON.
    return results

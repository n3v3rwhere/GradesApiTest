# Import Session to define the database session type
from sqlalchemy.orm import Session

# Import SQLAlchemy functions for database-level aggregation.
# func.avg() calculates averages in PostgreSQL.
# func.round() rounds numeric results.
from sqlalchemy import func, Numeric

# Import Student because this function creates student record
from models import Student, Course, Grade

# Import date to define the student's date of birth type.
from datetime import date



# Define a function that creates a new student.
def create_student(
    db: Session,
    full_name: str,
    email: str,
    date_of_birth: date | None = None
):
    # Attempt to create and save the new student.
    try:
        # Create a new Student ORM object.
        new_student = Student(
            full_name=full_name,
            email=email,
            date_of_birth=date_of_birth
        )

        # Add the student object to the current database session.
        db.add(new_student)

        # Commit the INSERT transaction.
        db.commit()

        # Refresh the object to retrieve database-generated values.
        db.refresh(new_student)

    # Handle database errors.
    except Exception:
        # Roll back the failed transaction.
        db.rollback()

        # Propagate the original exception to the caller.
        raise

    # Return the newly created student.
    return new_student



# Retrieve one student using their primary key.
def get_student_by_id(
    db: Session,
    student_id: int
):
    # Retrieve the student directly by primary key.
    # Return None if no student with this ID exists.
    student = db.get(Student, student_id)

    # Return the retrieved student.
    return student


# Retrieve students from the database with pagination and optional name filtering.
def get_all_students(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    name: str | None = None
):
    # Reject negative skip values.
    if skip < 0:
        raise ValueError("Skip must be greater than or equal to zero.")

    # Reject limits outside the allowed range.
    if limit < 1 or limit > 100:
        raise ValueError("Limit must be between 1 and 100.")

    # Start building a query for the Student table.
    query = db.query(Student)

    # Apply a case-insensitive partial match if a name was provided.
    if name:
        query = query.filter(Student.full_name.ilike(f"%{name}%"))

    # Sort students by ID, apply pagination, and execute the query.
    students = (
        query
        .order_by(Student.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    # Return the filtered and paginated student records.
    return students

    
# Define a function that partially updates an existing student.
def update_student(
    db: Session,
    student_id: int,
    full_name: str | None = None,
    email: str | None = None,
    date_of_birth: date | None = None
    
):
    # Find the student using the primary key.
    student = db.get(Student, student_id)

    # Check whether the student exists.
    if student is None:
        return None

    # Attempt to update and save the student.
    try:
        # Update the full name only if a new value was provided.
        if full_name is not None:
            student.full_name = full_name

        # Update the email only if a new value was provided.
        if email is not None:
            student.email = email

        # Update the date of birth only if a new value was provided.
        if date_of_birth is not None:
            student.date_of_birth = date_of_birth

        # Commit the UPDATE transaction.
        db.commit()

        # Refresh the object with the latest database values.
        db.refresh(student)

    # Handle database errors.
    except Exception:
        # Roll back the failed transaction.
        db.rollback()

        # Propagate the original exception to the caller.
        raise

    # Return the updated student.
    return student



# Define a function that deletes an existing student and their grades.
def delete_student(
    db: Session,
    student_id: int
):
    # Find the student using its primary key.
    student = db.get(Student, student_id)

    # Check whether the student exists.
    if student is None:
        return None

    # Attempt to delete the student's grades and student in one transaction.
    try:
        # Find all grades associated with this student.
        db.query(Grade).filter(
            Grade.student_id == student_id
        ).delete(synchronize_session=False)

        # Mark the student object for deletion.
        db.delete(student)

        # Commit both deletion operations together.
        db.commit()

    # Handle database errors.
    except Exception:
        # Roll back the transaction if either deletion fails.
        db.rollback()

        # Propagate the original exception to the caller.
        raise

    # Return the deleted student object.
    return student



# Define a function that creates a new course.
def create_course(
    db: Session,
    course_name: str,
    mentor_name: str,
    credits: int
):
    # Attempt to create and save the new course.
    try:
        # Create a new Course ORM object.
        new_course = Course(
            course_name=course_name,
            mentor_name=mentor_name,
            credits=credits
        )

        # Add the course to the current database session.
        db.add(new_course)

        # Commit the INSERT transaction.
        db.commit()

        # Refresh the object to retrieve database-generated values.
        db.refresh(new_course)

    # Handle database errors.
    except Exception:
        # Roll back the failed transaction.
        db.rollback()

        # Propagate the original exception to the caller.
        raise

    # Return the newly created course.
    return new_course


# Retrieve one course using its primary key.
def get_course_by_id(
    db: Session,
    course_id: int
):
    # Retrieve the course directly by primary key.
    # Return None if no course with this ID exists.
    course = db.get(Course, course_id)

    # Return the retrieved course.
    return course


# Retrieve courses from the database with pagination.
def get_all_courses(
    db: Session,
    skip: int = 0,
    limit: int = 10
):
    # Reject negative skip values.
    if skip < 0:
        raise ValueError("Skip must be greater than or equal to zero.")

    # Reject limits outside the allowed range.
    if limit < 1 or limit > 100:
        raise ValueError("Limit must be between 1 and 100.")

    # Query courses in ascending ID order.
    # Skip the requested number of records.
    # Retrieve no more than the requested limit.
    courses = (
        db.query(Course)
        .order_by(Course.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    # Return the paginated course records.
    return courses




# Define a function that partially updates an existing course.
def update_course(
    db: Session,
    course_id: int,
    course_name: str | None = None,
    mentor_name: str | None = None,
    credits: int | None = None
):
    # Find the course using its primary key.
    course = db.get(Course, course_id)

    # Check whether the course exists.
    if course is None:
        return None

    # Attempt to update and save the course.
    try:
        # Update the course name only if a new value was provided.
        if course_name is not None:
            course.course_name = course_name

        # Update the mentor's name only if a new value was provided.
        if mentor_name is not None:
            course.mentor_name = mentor_name

        # Update credits only if a new value was provided.
        if credits is not None:
            course.credits = credits

        # Commit the UPDATE transaction.
        db.commit()

        # Refresh the object with the latest database values.
        db.refresh(course)

    # Handle database errors.
    except Exception:
        # Roll back the failed transaction.
        db.rollback()

        # Propagate the original exception to the caller.
        raise

    # Return the updated course.
    return course



# Define a function that deletes an existing course.
def delete_course(
    db: Session,
    course_id: int
):
    # Find the course using its primary key.
    course = db.get(Course, course_id)

    # Check whether the course exists.
    if course is None:
        return None

    # Attempt to delete and save the change.
    try:
        # Mark the course object for deletion.
        db.delete(course)

        # Commit the DELETE transaction.
        db.commit()

    # Handle database errors, including foreign key violations.
    except Exception:
        # Roll back the failed transaction.
        db.rollback()

        # Propagate the original exception to the caller.
        raise

    # Return the deleted course object.
    return course



# Define a function that creates a new grade.
def create_grade(
    db: Session,
    student_id: int,
    course_id: int,
    grade: float
):
    # Attempt to create and save the new grade.
    try:
        # Create a new Grade ORM object.
        new_grade = Grade(
            student_id=student_id,
            course_id=course_id,
            grade=grade
        )

        # Add the grade to the current database session.
        db.add(new_grade)

        # Commit the INSERT transaction.
        db.commit()

        # Refresh the object to retrieve database-generated values.
        db.refresh(new_grade)

    # Handle database errors.
    except Exception:
        # Roll back the failed transaction.
        db.rollback()

        # Propagate the original exception to the caller.
        raise

    # Return the newly created grade.
    return new_grade



# Retrieve one grade using its primary key.
def get_grade_by_id(
    db: Session,
    grade_id: int
):
    # Retrieve the grade directly by primary key.
    # Return None if no grade with this ID exists.
    grade = db.get(Grade, grade_id)

    # Return the retrieved grade.
    return grade


# Retrieve grades from the database with pagination.
def get_all_grades(
    db: Session,
    skip: int = 0,
    limit: int = 10
):
    # Reject negative skip values.
    if skip < 0:
        raise ValueError("Skip must be greater than or equal to zero.")

    # Reject limits outside the allowed range.
    if limit < 1 or limit > 100:
        raise ValueError("Limit must be between 1 and 100.")

    # Query grades in ascending ID order.
    # Skip the requested number of records.
    # Retrieve no more than the requested limit.
    grades = (
        db.query(Grade)
        .order_by(Grade.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    # Return the paginated grade records.
    return grades



# Retrieve all grades belonging to a specific student.
def get_grades_by_student(
    db: Session,
    student_id: int
):
    # Find all grades associated with the requested student.
    grades = (
        db.query(Grade)
        .filter(Grade.student_id == student_id)
        .order_by(Grade.id)
        .all()
    )

    # Return the student's grades.
    # An empty list is returned if the student has no grades.
    return grades



# Define a function that updates an existing grade.
def update_grade(
    db: Session,
    grade_id: int,
    new_grade: float
):
    # Find the grade using its primary key.
    grade = db.get(Grade, grade_id)

    # Check whether the grade exists.
    if grade is None:
        return None

    # Attempt to update and save the grade.
    try:
        # Assign the new grade value.
        grade.grade = new_grade

        # Commit the UPDATE transaction.
        db.commit()

        # Refresh the object with the latest database values.
        db.refresh(grade)

    # Handle database errors.
    except Exception:
        # Roll back the failed transaction.
        db.rollback()

        # Propagate the original exception to the caller.
        raise

    # Return the updated grade.
    return grade


# Define a function that deletes an existing grade.
def delete_grade(
    db: Session,
    grade_id: int
):
    # Find the grade using its primary key.
    grade = db.get(Grade, grade_id)

    # Check whether the grade exists.
    if grade is None:
        return None

    # Attempt to delete and save the change.
    try:
        # Mark the grade object for deletion.
        db.delete(grade)

        # Commit the DELETE transaction.
        db.commit()

    # Handle database errors.
    except Exception:
        # Roll back the failed transaction.
        db.rollback()

        # Propagate the original exception to the caller.
        raise

    # Return the deleted grade object.
    return grade



# Define a function that calculates the average grade for each student.
def get_student_averages(db: Session):
    # Build a query that joins students with their grades.
    # JOIN excludes students who do not have any grades.
    # GROUP BY produces one result row per student.
    # AVG calculates the average grade in PostgreSQL.
    # ROUND limits the average to two decimal places.
    # COUNT counts how many grades (courses) the student has.
    results = (
        db.query(
            Student.id.label("student_id"),
            Student.full_name.label("full_name"),
            func.round(
                func.avg(Grade.grade).cast(Numeric),
                2
            ).label("average_grade"),
            func.count(Grade.id).label("courses_taken")
        )
        .join(Grade, Grade.student_id == Student.id)
        .group_by(Student.id, Student.full_name)
        .order_by(Student.id)
        .all()
    )

    # Return the aggregated results.
    return results



# Define a function that calculates the average grade for each course.
def get_course_averages(db: Session):
    # Build a query that joins courses with their grades.
    # JOIN excludes courses that do not have any grades.
    # GROUP BY produces one result row per course.
    # AVG calculates the average grade in PostgreSQL.
    # CAST converts the REAL average to NUMERIC for rounding.
    # ROUND limits the average to two decimal places.
    # COUNT counts how many grades (students) the course has.
    results = (
        db.query(
            Course.id.label("course_id"),
            Course.course_name.label("course_name"),
            func.round(
                func.avg(Grade.grade).cast(Numeric),
                2
            ).label("average_grade"),
            func.count(Grade.id).label("students_graded")
        )
        .join(Grade, Grade.course_id == Course.id)
        .group_by(Course.id, Course.course_name)
        .order_by(Course.id)
        .all()
    )

    # Return the aggregated results.
    return results


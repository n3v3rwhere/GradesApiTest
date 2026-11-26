# Grades API

A RESTful API built with **FastAPI**, **SQLAlchemy**, and **PostgreSQL** for managing students, courses, and grades.

## Features

- Create, retrieve, update, and delete students.
- Create, retrieve, update, and delete courses.
- Create, retrieve, update, and delete grades.
- Retrieve all grades belonging to a specific student.
- Search students by name using case-insensitive partial matching.
- Pagination for list endpoints.
- Input validation using Pydantic.
- Appropriate HTTP status codes and error handling.
- Student and course average-grade reports calculated using SQL aggregation.
- PostgreSQL persistence with SQLAlchemy ORM.

## Technology Stack

- Python 3.14
- FastAPI
- Uvicorn
- SQLAlchemy
- PostgreSQL
- Psycopg2
- Pydantic
- Pytest

## Project Structure

```text
grades_api_test/
├── .env                  # Local database configuration (not committed)
├── .gitignore
├── README.md
├── crud.py               # Database CRUD and reporting operations
├── database.py           # SQLAlchemy engine and Base
├── dependencies.py       # Database session dependency
├── main.py               # FastAPI application and API endpoints
├── models.py             # SQLAlchemy ORM models
├── requirements.txt      # Python dependencies
├── schemas.py            # Pydantic request and response schemas
├── student_grades.sql    # Database schema and sample data
├── test_grades_api.py    # Automated API acceptance tests
└── scripts/
    ├── __init__.py
    ├── manual_connection.py
    ├── manual_crud.py
    ├── manual_delete.py
    ├── manual_models.py
    ├── manual_orm.py
    ├── manual_read.py
    └── manual_update.py
```

## 1. PostgreSQL Setup

Create a PostgreSQL database named `school`.

If using Docker, ensure that your PostgreSQL container is running and that port `5432` is accessible from your local machine.

Example database creation command:

```sql
CREATE DATABASE school;
```

If you are using an existing PostgreSQL container named `pg`, you can access PostgreSQL with:

```bash
docker exec -it pg psql -U YOUR_POSTGRES_USER
```

Replace `YOUR_POSTGRES_USER` with the PostgreSQL username configured for your container.

## 2. Initialize the Database

The SQL script `student_grades.sql` contains:

- Table definitions for students, courses, and grades.
- Initial sample records.
- Example SQL queries.
- Example UPDATE and DELETE operations.

Run the script against a newly created, empty database:

```bash
docker exec -i pg psql -U YOUR_POSTGRES_USER -d school < student_grades.sql
```

Replace `YOUR_POSTGRES_USER` with your PostgreSQL username.

**Important:** Execute this script only once against a fresh database. It is not designed to be rerun because it creates tables without `IF NOT EXISTS` and inserts fixed sample records. It also contains demonstration UPDATE and DELETE statements, including deletion of one sample student and their grades.

Do not rerun the script against a database that already contains the project tables or data.

### Database Time Zone

The database uses the `Asia/Seoul` time zone so that PostgreSQL's `CURRENT_DATE` is consistent with the local date used by Python.

For a new database, configure it with:

```sql
ALTER DATABASE school SET timezone TO 'Asia/Seoul';
```

This setting applies to new database connections.

## 3. Environment Configuration

Create a `.env` file in the project root directory.

Add the following configuration:

```env
DATABASE_URL=postgresql+psycopg2://DB_USER:DB_PASSWORD@localhost:5432/school
```

Replace `DB_USER` and `DB_PASSWORD` with your PostgreSQL credentials.

Do not commit `.env` to Git because it contains database credentials.

The `.gitignore` file excludes `.env` from version control.

## 4. Python Environment Setup

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

## 5. Start the API

Run the application from the project directory:

```bash
python -m uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## 6. API Documentation

FastAPI automatically generates interactive Swagger documentation.

Open:

```text
http://127.0.0.1:8000/docs
```

Alternative ReDoc documentation:

```text
http://127.0.0.1:8000/redoc
```

## 7. API Endpoints

### Students

| Method | Endpoint | Description |
|---|---|---|
| POST | `/students` | Create a student |
| GET | `/students` | Retrieve students with pagination and optional name filtering |
| GET | `/students/{student_id}` | Retrieve a student by ID |
| PATCH | `/students/{student_id}` | Partially update a student |
| DELETE | `/students/{student_id}` | Delete a student and associated grades |
| GET | `/students/{student_id}/grades` | Retrieve all grades for a student |

### Courses

| Method | Endpoint | Description |
|---|---|---|
| POST | `/courses` | Create a course |
| GET | `/courses` | Retrieve courses with pagination |
| GET | `/courses/{course_id}` | Retrieve a course by ID |
| PATCH | `/courses/{course_id}` | Partially update a course |
| DELETE | `/courses/{course_id}` | Delete a course if no grades reference it |

### Grades

| Method | Endpoint | Description |
|---|---|---|
| POST | `/grades` | Create a grade |
| GET | `/grades` | Retrieve grades with pagination |
| GET | `/grades/{grade_id}` | Retrieve a grade by ID |
| PATCH | `/grades/{grade_id}` | Update a grade |
| DELETE | `/grades/{grade_id}` | Delete a grade |

### Reports

| Method | Endpoint | Description |
|---|---|---|
| GET | `/reports/student-averages` | Retrieve average grades grouped by student |
| GET | `/reports/course-averages` | Retrieve average grades grouped by course |

The average-grade reports use SQL JOIN, GROUP BY, AVG, and ROUND operations. Students and courses without grades are excluded from the results.

## 8. Testing

The project includes an automated API acceptance test suite and separate manual scripts.

### Automated API Tests

The file `test_grades_api.py` contains 36 acceptance tests covering:

- Student CRUD operations.
- Course CRUD operations.
- Grade creation, retrieval, updating, and deletion.
- Input validation and HTTP status codes.
- Pagination and student name filtering.
- Student and course average-grade reports.
- Referential integrity and deletion behavior.

Run all automated tests from the project root:

```bash
python -m pytest -v
```

To run only the acceptance test file:

```bash
python -m pytest -v test_grades_api.py
```

### Manual Scripts

Additional standalone scripts are stored in the `scripts/` directory.

They provide manual checks for database connectivity, ORM models, database queries, and CRUD operations.

Run an individual script from the project root using:

```bash
python -m scripts.manual_connection
python -m scripts.manual_models
python -m scripts.manual_orm
python -m scripts.manual_crud
python -m scripts.manual_read
python -m scripts.manual_update
python -m scripts.manual_delete
```

These scripts are supplementary manual checks. They are not part of the automated pytest suite.

## 9. Deletion Policies

### Students

When a student is deleted, all associated grade records are deleted first within the same database transaction.

This prevents orphaned grade records and ensures that the student deletion and related grade deletions succeed or fail together.

### Courses

A course cannot be deleted while associated grade records exist.

The API returns HTTP `409 Conflict` when related records prevent deletion.

This policy preserves referential integrity and prevents accidental loss of academic records.

## 10. HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | Successful retrieval or update |
| 201 | Resource created |
| 204 | Resource deleted successfully |
| 400 | Invalid student or course reference when creating a grade |
| 404 | Requested resource not found |
| 409 | Database conflict, such as duplicate email or restricted course deletion |
| 422 | Request validation error |

## 11. Notes

- The PostgreSQL database must be running before starting the API.
- The `.env` file must exist and contain a valid `DATABASE_URL`.
- The SQL initialization script should only be executed against a fresh database.
- Database constraints enforce unique student emails, valid grade ranges, positive course credits, and unique student-course grade combinations.
- SQLAlchemy models mirror the existing PostgreSQL schema.
- The automated acceptance test suite has been verified with **36 passing tests**.
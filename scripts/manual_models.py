
# Import the three ORM models from models.py.
from models import Student, Course, Grade

# Import Base to inspect the registered database tables.
from database import Base

# Print the table names registered with SQLAlchemy.
print("Registered tables:", list(Base.metadata.tables.keys()))

# Verify that the Student model maps to the students table.
print("Student table:", Student.__tablename__)

# Verify that the Course model maps to the courses table.
print("Course table:", Course.__tablename__)

# Verify that the Grade model maps to the grades table.
print("Grade table:", Grade.__tablename__)

# Print a success message if all imports worked.
print("All models imported successfully.")

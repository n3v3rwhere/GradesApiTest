# Import the SQLAlchemy text function.
# It allows us to execute a raw SQL statement.
from sqlalchemy import text

# Import the engine from our database.py file.
from database import engine

# Open a database connection.
# The with statement automatically closes the connection afterward.
with engine.connect() as connection:

    # Execute a simple SQL query.
    # SELECT 1 is commonly used to verify database connectivity.
    result = connection.execute(text("SELECT 1"))

    # Retrieve the first value from the query result.
    value = result.scalar()

    # Print the result to the terminal.
    print("Database connection successful:", value)
# Importing the os module. It allows Python to acces envuronment variables.
import os

# This function loads variables ctored in your .env file.
from dotenv import load_dotenv

# create_engine creates the object pesponsible for database connectivity.
from sqlalchemy import create_engine

# Base will be the parent class of all your ORM models.
from sqlalchemy.orm import declarative_base

# Loading environmet variables from the .env file.
# After this operation, DATABASE_URL can be accessed using os.getenv().
load_dotenv()


# Retrieve the PostgreSQL connection URL from environment.
# URL contains database username, password, host, prt and database name.
DATABASE_URL = os.getenv("DATABASE_URL")

# Check if DATABASE_URL was successfully loaded. If not, stop execution.
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not configured. Check your .env file")


# Create the SQLAlchemy Engine.
# The engine manages connection between your Pyhton application and PostgreSQL.
# pool_pre_ping=True checks whether a database connection is still alive before SQLAlchemy uses it
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# Create delarative Base class
# Alll your database models will inherit from Base.
# SQLAlchemy uses this inheritance to map Python classes to dtabase tables.
Base = declarative_base()


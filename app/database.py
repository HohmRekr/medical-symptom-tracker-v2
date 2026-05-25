from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# The URL tells SQLAlchemy what kind of database to use and where to find it.
DATABASE_URL = "sqlite:///symptom_tracker.db"

# The engine is the core connection to the database.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# SessionLocal is a factory for creating database sessions.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is the foundation class that all database models inherit from.
Base = declarative_base()


def get_db():
    # Create a new database session for this request.
    db = SessionLocal()
    try:
        # Hand the session to the route function that requested it.
        yield db
    finally:
        # Always close the session when the request is finished,
        # whether it succeeded or raised an error.
        db.close()
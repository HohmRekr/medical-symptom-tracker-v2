from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime, timezone
from app.database import Base

# SymptomEntry is a SQLAlchemy model.
# It represents both a Python class and a database table at the same time.
# Each instance of this class will correspond to one row in the table.
class SymptomEntry(Base):

    # __tablename__ tells SQLAlchemy what to name the actual table in the database.
    __tablename__ = "symptom_entries"

    # id is the primary key — a unique number that identifies each row.
    # primary_key=True means SQLite will assign and manage this number automatically.
    # index=True creates a database index on this column, making lookups by id faster.
    id = Column(Integer, primary_key=True, index=True)

    # symptom stores the name of the symptom as a string (e.g. "Pain", "Fatigue").
    # nullable=False means this field is required — the database will reject any
    # row that tries to save without a symptom value.
    symptom = Column(String, nullable=False)

    # severity stores the severity rating as an integer (1–10).
    # The 1–10 validation is enforced by Pydantic in schemas.py before data
    # ever reaches the database — the database just stores whatever integer arrives.
    severity = Column(Integer, nullable=False)

    # logged_at stores the date and time the user reported the symptom.
    # This will be set explicitly in the route when saving the entry.
    logged_at = Column(DateTime, nullable=False)

    # created_at stores the date and time the database row itself was created.
    # default=... means SQLAlchemy sets this automatically at insert time —
    # you never have to pass it manually. It uses UTC time for consistency.
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
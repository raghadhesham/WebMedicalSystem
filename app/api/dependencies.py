# app/api/dependencies.py
from db.session import SessionLocal


def get_db():
    """
    Dependency function that yields a new database session for each request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

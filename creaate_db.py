# create_db.py
from sqlalchemy import create_engine
from models import Base

engine = create_engine("sqlite:///clinic.db", echo=True, future=True)
Base.metadata.create_all(engine)


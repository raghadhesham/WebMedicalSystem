# create_db.py
from db.session import engine
from .models import Base

print("Creating database tables...")
Base.metadata.create_all(engine)
print("Database tables created successfully.")



"""
ChurnGuard AI - Database Initialization

Creates all registered SQLAlchemy tables in MySQL.
"""

from backend.database.connection import engine
from backend.database.base import Base

# Import all models so SQLAlchemy registers them.
from backend.models import (
    User,
    Customer,
    Prediction,
    ModelRegistry,
    RetentionCampaign,
)


def initialize_database():
    print("Initializing ChurnGuard AI database...")

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")

    print("\nRegistered tables:")
    for table_name in Base.metadata.tables:
        print(f"- {table_name}")


if __name__ == "__main__":
    initialize_database()

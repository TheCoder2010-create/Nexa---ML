"""Test configuration and fixtures."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ceval.db.database import Base


@pytest.fixture
def db_session():
    """Create a test database session."""
    # Use in-memory SQLite for tests
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    yield session
    
    session.close()
    Base.metadata.drop_all(engine)


@pytest.fixture
def sample_evaluation_data():
    """Sample data for evaluation tests."""
    return {
        "prompt": "What is 2+2?",
        "response": "2+2 equals 4.",
        "model_name": "gpt-4o",
        "domain": "math",
    }

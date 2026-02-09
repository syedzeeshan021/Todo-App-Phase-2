import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

import main
import models
import config
import db


# Create a test database
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(bind=engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    main.app.dependency_overrides[db.get_session] = get_session_override
    client = TestClient(main.app)
    yield client
    main.app.dependency_overrides.clear()


def test_create_user(client: TestClient, session: Session):
    response = client.post(
        "/api/auth/signup",
        json={
            "email": "testuser@example.com",
            "password": "securepassword",
            "name": "Test User"
        }
    )
    data = response.json()
    
    assert response.status_code == 200
    assert data["email"] == "testuser@example.com"
    assert data["name"] == "Test User"


def test_authentication_flow(client: TestClient, session: Session):
    # First, create a user
    signup_response = client.post(
        "/api/auth/signup",
        json={
            "email": "testuser@example.com",
            "password": "securepassword",
            "name": "Test User"
        }
    )
    assert signup_response.status_code == 200
    
    # Then, sign in
    signin_response = client.post(
        "/api/auth/signin",
        json={
            "email": "testuser@example.com",
            "password": "securepassword"
        }
    )
    assert signin_response.status_code == 200
    
    data = signin_response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
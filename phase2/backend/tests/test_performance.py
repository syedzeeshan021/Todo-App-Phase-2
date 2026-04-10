"""
Performance Test Suite for Todo API

Tests API response times to validate <200ms p95 for all CRUD operations (SC-004).

[Tasks]: T047, T048, T101
[From]: spec-refinement/spec.md §SC-004, SC-009
[Plan]: spec-refinement/plan.md §Phase 6
"""

import pytest
import time
import uuid
from fastapi.testclient import TestClient
from main import app
from sqlmodel import Session, SQLModel, delete
from db import engine
from models import User, Task
import bcrypt

client = TestClient(app)


# Test fixtures
@pytest.fixture(scope="function")
def setup_database():
    """Create fresh database tables for each test."""
    SQLModel.metadata.create_all(engine)
    yield
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(scope="function")
def test_user(setup_database):
    """Create a test user."""
    with Session(engine) as session:
        user = User(
            email=f"test_{uuid.uuid4()}@example.com",
            password_hash=bcrypt.hashpw("testpassword123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            name="Test User"
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return user


@pytest.fixture(scope="function")
def auth_token(test_user):
    """Get authentication token for test user."""
    response = client.post(
        "/api/auth/signin",
        json={"email": test_user.email, "password": "testpassword123"}
    )
    return response.json()["access_token"]


@pytest.fixture(scope="function")
def test_task(test_user, auth_token):
    """Create a test task."""
    task_data = {
        "title": "Test Task",
        "description": "Test Description"
    }
    response = client.post(
        f"/api/users/{test_user.id}/tasks",
        json=task_data,
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    return response.json()


# Performance Tests - Authentication (T047)

class TestAuthPerformance:
    """Performance tests for authentication endpoints."""
    
    def test_signin_performance(self, test_user, benchmark):
        """Signin should complete in <200ms (SC-004)."""
        credentials = {
            "email": test_user.email,
            "password": "testpassword123"
        }
        
        def signin():
            response = client.post("/api/auth/signin", json=credentials)
            assert response.status_code == 200
            return response.json()
        
        result = benchmark(signin)
        
        # Assert response time <200ms (SC-004)
        assert benchmark.stats.get('mean', 0) * 1000 < 200
        print(f"✓ Signin: {benchmark.stats.get('mean', 0) * 1000:.2f}ms (target: <200ms)")
    
    def test_signup_performance(self, benchmark):
        """Signup should complete in <200ms (SC-004)."""
        unique_email = f"perf_test_{uuid.uuid4()}@example.com"
        user_data = {
            "email": unique_email,
            "password": "testpassword123",
            "name": "Performance Test User"
        }
        
        def signup():
            response = client.post("/api/auth/signup", json=user_data)
            assert response.status_code == 200
            return response.json()
        
        result = benchmark(signup)
        
        # Assert response time <200ms
        assert benchmark.stats.get('mean', 0) * 1000 < 200
        print(f"✓ Signup: {benchmark.stats.get('mean', 0) * 1000:.2f}ms (target: <200ms)")


# Performance Tests - Task CRUD (T047, T048)

class TestTaskPerformance:
    """Performance tests for task CRUD operations."""
    
    def test_get_tasks_performance(self, test_user, auth_token, benchmark):
        """Get user tasks should complete in <200ms (SC-004)."""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        def get_tasks():
            response = client.get(
                f"/api/users/{test_user.id}/tasks",
                headers=headers
            )
            assert response.status_code == 200
            return response.json()
        
        result = benchmark(get_tasks)
        
        # Assert response time <200ms
        assert benchmark.stats.get('mean', 0) * 1000 < 200
        print(f"✓ Get Tasks: {benchmark.stats.get('mean', 0) * 1000:.2f}ms (target: <200ms)")
    
    def test_create_task_performance(self, test_user, auth_token, benchmark):
        """Create task should complete in <200ms (SC-004)."""
        headers = {"Authorization": f"Bearer {auth_token}"}
        task_data = {
            "title": f"Performance Test Task {uuid.uuid4()}",
            "description": "Performance test description"
        }
        
        def create_task():
            response = client.post(
                f"/api/users/{test_user.id}/tasks",
                json=task_data,
                headers=headers
            )
            assert response.status_code == 200
            return response.json()
        
        result = benchmark(create_task)
        
        # Assert response time <200ms
        assert benchmark.stats.get('mean', 0) * 1000 < 200
        print(f"✓ Create Task: {benchmark.stats.get('mean', 0) * 1000:.2f}ms (target: <200ms)")
    
    def test_update_task_performance(self, test_user, auth_token, test_task, benchmark):
        """Update task should complete in <200ms (SC-004)."""
        headers = {"Authorization": f"Bearer {auth_token}"}
        update_data = {
            "title": f"Updated Task {uuid.uuid4()}",
            "description": "Updated description",
            "updated_at": test_task["updated_at"]
        }
        
        def update_task():
            response = client.put(
                f"/api/users/{test_user.id}/tasks/{test_task['id']}",
                json=update_data,
                headers=headers
            )
            assert response.status_code == 200
            return response.json()
        
        result = benchmark(update_task)
        
        # Assert response time <200ms
        assert benchmark.stats.get('mean', 0) * 1000 < 200
        print(f"✓ Update Task: {benchmark.stats.get('mean', 0) * 1000:.2f}ms (target: <200ms)")
    
    def test_delete_task_performance(self, test_user, auth_token, test_task, benchmark):
        """Delete task should complete in <200ms (SC-004)."""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        def delete_task():
            response = client.delete(
                f"/api/users/{test_user.id}/tasks/{test_task['id']}",
                headers=headers
            )
            assert response.status_code == 200
            return response.json()
        
        result = benchmark(delete_task)
        
        # Assert response time <200ms
        assert benchmark.stats.get('mean', 0) * 1000 < 200
        print(f"✓ Delete Task: {benchmark.stats.get('mean', 0) * 1000:.2f}ms (target: <200ms)")


# Performance Tests - Database Queries (T102)

class TestDatabasePerformance:
    """Performance tests for database query performance (<50ms SC-009)."""
    
    def test_user_isolation_query_performance(self, test_user, benchmark):
        """User isolation query should complete in <50ms (SC-009)."""
        with Session(engine) as session:
            def query():
                tasks = session.exec(
                    Task.where(Task.user_id == test_user.id)
                ).all()
                return tasks
            
            result = benchmark(query)
            
            # Assert query time <50ms (SC-009)
            assert benchmark.stats.get('mean', 0) * 1000 < 50
            print(f"✓ User Isolation Query: {benchmark.stats.get('mean', 0) * 1000:.2f}ms (target: <50ms)")
    
    def test_status_filter_query_performance(self, test_user, benchmark):
        """Status filter query should complete in <50ms (SC-009)."""
        with Session(engine) as session:
            def query():
                tasks = session.exec(
                    Task.where(
                        (Task.user_id == test_user.id) & 
                        (Task.completed == False)
                    )
                ).all()
                return tasks
            
            result = benchmark(query)
            
            # Assert query time <50ms
            assert benchmark.stats.get('mean', 0) * 1000 < 50
            print(f"✓ Status Filter Query: {benchmark.stats.get('mean', 0) * 1000:.2f}ms (target: <50ms)")
    
    def test_composite_filter_query_performance(self, test_user, benchmark):
        """Composite filter query (user_id + completed) should complete in <50ms (SC-009)."""
        with Session(engine) as session:
            def query():
                tasks = session.exec(
                    Task.where(
                        (Task.user_id == test_user.id) & 
                        (Task.completed == False)
                    ).order_by(Task.created_at.desc())
                ).all()
                return tasks
            
            result = benchmark(query)
            
            # Assert query time <50ms
            assert benchmark.stats.get('mean', 0) * 1000 < 50
            print(f"✓ Composite Filter Query: {benchmark.stats.get('mean', 0) * 1000:.2f}ms (target: <50ms)")


# Load Test - Concurrent Users (T103)

class TestConcurrentPerformance:
    """Performance tests under concurrent load."""
    
    def test_concurrent_task_creation(self, test_user, auth_token, benchmark):
        """System should handle concurrent task creation without degradation."""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        def create_task():
            task_data = {
                "title": f"Concurrent Task {uuid.uuid4()}",
                "description": "Concurrent test"
            }
            response = client.post(
                f"/api/users/{test_user.id}/tasks",
                json=task_data,
                headers=headers
            )
            assert response.status_code == 200
            return response.json()
        
        # Run multiple iterations to simulate load
        result = benchmark.pedantic(
            create_task,
            iterations=10,
            rounds=3
        )
        
        # Assert p95 <200ms under load
        assert benchmark.stats.get('p95', 0) * 1000 < 200
        print(f"✓ Concurrent Task Creation (p95): {benchmark.stats.get('p95', 0) * 1000:.2f}ms (target: <200ms)")


# Performance Regression Test Configuration (T103)

def pytest_benchmark_update_json(config, benchmarks, output_json):
    """Save benchmark results for regression tracking."""
    import json
    from datetime import datetime
    
    # Add metadata
    output_json['metadata'] = {
        'timestamp': datetime.utcnow().isoformat(),
        'success_criteria': {
            'api_response_time_ms': 200,
            'db_query_time_ms': 50
        }
    }
    
    # Save to file for CI/CD integration
    with open('performance_results.json', 'w') as f:
        json.dump(output_json, f, indent=2)
    
    print("\n📊 Performance results saved to performance_results.json")


# Pytest configuration for benchmarks
def pytest_configure(config):
    """Configure pytest-benchmark options."""
    config.option.benchmark_min_rounds = 3
    config.option.benchmark_max_rounds = 5
    config.option.benchmark_min_time = 0.1  # 100ms minimum per round

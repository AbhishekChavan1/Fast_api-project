import pytest
import sys
import os
from fastapi.testclient import TestClient
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from main import app
from backend.web.auth_routes import hash_password
from backend.data.user_data import create_user, get_user_by_email
from backend.model.user import User

# Create test client
client = TestClient(app)

class TestHealthEndpoints:
    """Test health and debug endpoints"""
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/api/health")
        
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
    
    def test_root_endpoint(self):
        """Test root endpoint serves frontend"""
        response = client.get("/")
        
        assert response.status_code == 200
        # Should return HTML
        assert "text/html" in response.headers.get("content-type", "")


class TestAuthEndpoints:
    """Test authentication endpoints"""
    
    def test_register_new_user(self):
        """Test user registration"""
        unique_id = os.getpid()
        user_data = {
            "username": f"apiuser_{unique_id}",
            "email": f"apiuser_{unique_id}@example.com",
            "password": "testpass123",
            "is_active": True
        }
        
        response = client.post("/auth/register", json=user_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "user" in data
        assert data["user"]["username"] == user_data["username"]
        assert data["user"]["email"] == user_data["email"]
        assert data["token_type"] == "bearer"
    
    def test_register_duplicate_email(self):
        """Test registration with duplicate email fails"""
        unique_id = os.getpid()
        user_data = {
            "username": f"dupuser_{unique_id}",
            "email": f"duplicate_{unique_id}@example.com",
            "password": "testpass123",
            "is_active": True
        }
        
        # Register first time
        response1 = client.post("/auth/register", json=user_data)
        assert response1.status_code == 200
        
        # Try to register again with same email
        user_data["username"] = f"dupuser2_{unique_id}"  # Different username
        response2 = client.post("/auth/register", json=user_data)
        
        assert response2.status_code == 400
        assert "already registered" in response2.json()["detail"].lower()
    
    def test_login_success(self):
        """Test successful login"""
        unique_id = os.getpid()
        email = f"loginuser_{unique_id}@example.com"
        password = "loginpass123"
        
        # Create user first
        user = User(
            id=None,
            username=f"loginuser_{unique_id}",
            email=email,
            password=hash_password(password),
            is_active=True
        )
        create_user(user)
        
        # Try to login
        login_data = {
            "email": email,
            "password": password
        }
        
        response = client.post("/auth/login", json=login_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "user" in data
        assert data["user"]["email"] == email
    
    def test_login_wrong_password(self):
        """Test login with wrong password fails"""
        unique_id = os.getpid()
        email = f"wrongpass_{unique_id}@example.com"
        
        # Create user
        user = User(
            id=None,
            username=f"wrongpass_{unique_id}",
            email=email,
            password=hash_password("correctpass"),
            is_active=True
        )
        create_user(user)
        
        # Try to login with wrong password
        login_data = {
            "email": email,
            "password": "wrongpass"
        }
        
        response = client.post("/auth/login", json=login_data)
        
        assert response.status_code == 401
        assert "incorrect" in response.json()["detail"].lower()
    
    def test_login_nonexistent_user(self):
        """Test login with non-existent user fails"""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "anypassword"
        }
        
        response = client.post("/auth/login", json=login_data)
        
        assert response.status_code == 401


class TestTaskEndpoints:
    """Test task management endpoints"""
    
    @pytest.fixture
    def auth_headers(self):
        """Create a user and return auth headers"""
        unique_id = os.getpid()
        user_data = {
            "username": f"taskuser_{unique_id}",
            "email": f"taskuser_{unique_id}@example.com",
            "password": "testpass123",
            "is_active": True
        }
        
        response = client.post("/auth/register", json=user_data)
        token = response.json()["access_token"]
        
        return {"Authorization": f"Bearer {token}"}
    
    @pytest.fixture
    def second_user_headers(self):
        """Create a second user and return auth headers"""
        unique_id = os.getpid()
        user_data = {
            "username": f"taskuser2_{unique_id}",
            "email": f"taskuser2_{unique_id}@example.com",
            "password": "testpass456",
            "is_active": True
        }
        
        response = client.post("/auth/register", json=user_data)
        token = response.json()["access_token"]
        
        return {"Authorization": f"Bearer {token}"}
    
    def test_create_task_success(self, auth_headers):
        """Test creating a task"""
        task_data = {
            "id": None,
            "title": "Test Task from API",
            "description": "This is a test task",
            "completed": False,
            "owner_id": 1  # Will be overridden by backend
        }
        
        response = client.post("/tasks/", json=task_data, headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == task_data["title"]
        assert data["description"] == task_data["description"]
        assert data["completed"] is False
        assert "id" in data
    
    def test_create_task_without_auth(self):
        """Test creating a task without authentication fails"""
        task_data = {
            "id": None,
            "title": "Unauthorized Task",
            "description": "Should fail",
            "completed": False,
            "owner_id": 1
        }
        
        response = client.post("/tasks/", json=task_data)
        
        assert response.status_code == 401
    
    def test_get_all_tasks(self, auth_headers):
        """Test getting all tasks for current user"""
        # Create a couple of tasks
        for i in range(2):
            task_data = {
                "id": None,
                "title": f"Task {i}",
                "description": f"Description {i}",
                "completed": False,
                "owner_id": 1
            }
            client.post("/tasks/", json=task_data, headers=auth_headers)
        
        # Get all tasks
        response = client.get("/tasks/", headers=auth_headers)
        
        assert response.status_code == 200
        tasks = response.json()
        assert isinstance(tasks, list)
        assert len(tasks) >= 2
    
    def test_tasks_isolated_by_user(self, auth_headers, second_user_headers):
        """Test that users only see their own tasks"""
        # User 1 creates a task
        task1_data = {
            "id": None,
            "title": "User 1 Private Task",
            "description": "Only user 1 should see this",
            "completed": False,
            "owner_id": 1
        }
        response1 = client.post("/tasks/", json=task1_data, headers=auth_headers)
        task1_id = response1.json()["id"]
        
        # User 2 creates a task
        task2_data = {
            "id": None,
            "title": "User 2 Private Task",
            "description": "Only user 2 should see this",
            "completed": False,
            "owner_id": 2
        }
        response2 = client.post("/tasks/", json=task2_data, headers=second_user_headers)
        task2_id = response2.json()["id"]
        
        # User 1 gets their tasks
        user1_tasks = client.get("/tasks/", headers=auth_headers).json()
        user1_task_ids = [task["id"] for task in user1_tasks]
        
        # User 2 gets their tasks
        user2_tasks = client.get("/tasks/", headers=second_user_headers).json()
        user2_task_ids = [task["id"] for task in user2_tasks]
        
        # User 1 should see task1 but not task2
        assert task1_id in user1_task_ids
        assert task2_id not in user1_task_ids
        
        # User 2 should see task2 but not task1
        assert task2_id in user2_task_ids
        assert task1_id not in user2_task_ids
    
    def test_update_task(self, auth_headers):
        """Test updating a task"""
        # Create a task
        task_data = {
            "id": None,
            "title": "Original Title",
            "description": "Original description",
            "completed": False,
            "owner_id": 1
        }
        create_response = client.post("/tasks/", json=task_data, headers=auth_headers)
        task_id = create_response.json()["id"]
        
        # Update the task
        updated_data = {
            "id": task_id,
            "title": "Updated Title",
            "description": "Updated description",
            "completed": True,
            "owner_id": 1
        }
        
        response = client.put(f"/tasks/{task_id}", json=updated_data, headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["description"] == "Updated description"
        assert data["completed"] is True
    
    def test_update_other_users_task_fails(self, auth_headers, second_user_headers):
        """Test that users cannot update other users' tasks"""
        # User 1 creates a task
        task_data = {
            "id": None,
            "title": "User 1 Task",
            "description": "Protected",
            "completed": False,
            "owner_id": 1
        }
        create_response = client.post("/tasks/", json=task_data, headers=auth_headers)
        task_id = create_response.json()["id"]
        
        # User 2 tries to update User 1's task
        updated_data = {
            "id": task_id,
            "title": "Hacked Title",
            "description": "Should not work",
            "completed": True,
            "owner_id": 2
        }
        
        response = client.put(f"/tasks/{task_id}", json=updated_data, headers=second_user_headers)
        
        # Should be forbidden
        assert response.status_code == 403
    
    def test_delete_task(self, auth_headers):
        """Test deleting a task"""
        # Create a task
        task_data = {
            "id": None,
            "title": "Task to Delete",
            "description": "Will be deleted",
            "completed": False,
            "owner_id": 1
        }
        create_response = client.post("/tasks/", json=task_data, headers=auth_headers)
        task_id = create_response.json()["id"]
        
        # Delete the task
        response = client.delete(f"/tasks/{task_id}", headers=auth_headers)
        
        assert response.status_code == 200
        assert "deleted" in response.json()["message"].lower()
        
        # Verify it's deleted
        get_response = client.get(f"/tasks/{task_id}", headers=auth_headers)
        assert get_response.status_code == 404
    
    def test_delete_other_users_task_fails(self, auth_headers, second_user_headers):
        """Test that users cannot delete other users' tasks"""
        # User 1 creates a task
        task_data = {
            "id": None,
            "title": "Protected Task",
            "description": "Cannot be deleted by others",
            "completed": False,
            "owner_id": 1
        }
        create_response = client.post("/tasks/", json=task_data, headers=auth_headers)
        task_id = create_response.json()["id"]
        
        # User 2 tries to delete User 1's task
        response = client.delete(f"/tasks/{task_id}", headers=second_user_headers)
        
        # Should be forbidden
        assert response.status_code == 403
    
    def test_get_single_task(self, auth_headers):
        """Test getting a single task by ID"""
        # Create a task
        task_data = {
            "id": None,
            "title": "Single Task",
            "description": "Get me by ID",
            "completed": False,
            "owner_id": 1
        }
        create_response = client.post("/tasks/", json=task_data, headers=auth_headers)
        task_id = create_response.json()["id"]
        
        # Get the task
        response = client.get(f"/tasks/{task_id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == task_data["title"]
    
    def test_get_nonexistent_task(self, auth_headers):
        """Test getting a task that doesn't exist"""
        response = client.get("/tasks/999999", headers=auth_headers)
        
        assert response.status_code == 404


class TestCompleteWorkflow:
    """Test complete user workflows"""
    
    def test_register_login_create_manage_tasks(self):
        """Test complete workflow: register, login, create and manage tasks"""
        unique_id = os.getpid()
        
        # 1. Register a new user
        register_data = {
            "username": f"workflow_{unique_id}",
            "email": f"workflow_{unique_id}@example.com",
            "password": "workflow123",
            "is_active": True
        }
        register_response = client.post("/auth/register", json=register_data)
        assert register_response.status_code == 200
        token = register_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. Create multiple tasks
        tasks_created = []
        for i in range(3):
            task_data = {
                "id": None,
                "title": f"Workflow Task {i}",
                "description": f"Task {i} description",
                "completed": False,
                "owner_id": 1
            }
            response = client.post("/tasks/", json=task_data, headers=headers)
            assert response.status_code == 200
            tasks_created.append(response.json())
        
        # 3. Get all tasks
        all_tasks_response = client.get("/tasks/", headers=headers)
        assert all_tasks_response.status_code == 200
        all_tasks = all_tasks_response.json()
        assert len(all_tasks) >= 3
        
        # 4. Complete one task
        task_to_complete = tasks_created[0]
        task_to_complete["completed"] = True
        update_response = client.put(
            f"/tasks/{task_to_complete['id']}", 
            json=task_to_complete, 
            headers=headers
        )
        assert update_response.status_code == 200
        assert update_response.json()["completed"] is True
        
        # 5. Delete one task
        task_to_delete = tasks_created[1]
        delete_response = client.delete(
            f"/tasks/{task_to_delete['id']}", 
            headers=headers
        )
        assert delete_response.status_code == 200
        
        # 6. Verify final state
        final_tasks = client.get("/tasks/", headers=headers).json()
        final_task_ids = [task["id"] for task in final_tasks]
        
        # Should have completed task
        assert task_to_complete["id"] in final_task_ids
        # Should not have deleted task
        assert task_to_delete["id"] not in final_task_ids
    
    def test_logout_and_relogin(self):
        """Test that user can logout and login again"""
        unique_id = os.getpid()
        email = f"relogin_{unique_id}@example.com"
        password = "relogin123"
        
        # Register
        register_data = {
            "username": f"relogin_{unique_id}",
            "email": email,
            "password": password,
            "is_active": True
        }
        register_response = client.post("/auth/register", json=register_data)
        assert register_response.status_code == 200
        
        # Login again (simulating logout and relogin)
        login_data = {
            "email": email,
            "password": password
        }
        login_response = client.post("/auth/login", json=login_data)
        assert login_response.status_code == 200
        
        # Both tokens should work (they're different but both valid)
        token1 = register_response.json()["access_token"]
        token2 = login_response.json()["access_token"]
        
        # Create task with token1
        headers1 = {"Authorization": f"Bearer {token1}"}
        task1 = client.post("/tasks/", json={
            "id": None,
            "title": "Task 1",
            "description": "",
            "completed": False,
            "owner_id": 1
        }, headers=headers1)
        assert task1.status_code == 200
        
        # Get tasks with token2 (should see the same tasks)
        headers2 = {"Authorization": f"Bearer {token2}"}
        tasks = client.get("/tasks/", headers=headers2)
        assert tasks.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

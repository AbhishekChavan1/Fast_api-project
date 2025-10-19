import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from backend.model.task import Task
from backend.model.user import User
from backend.data.task_data import (
    create_task, 
    get_one_task, 
    get_all_tasks,
    get_tasks_by_owner,
    modify_task, 
    delete_task
)
from backend.data.user_data import create_user, get_user_by_email
from backend.web.auth_routes import hash_password
from error import NotFound, Duplicate

# Test fixtures
@pytest.fixture
def test_user():
    """Create a test user"""
    email = f"testuser_{os.getpid()}@example.com"
    
    # Check if user exists
    existing_user = get_user_by_email(email)
    if existing_user:
        return existing_user
    
    user = User(
        id=None,
        username=f"testuser_{os.getpid()}",
        email=email,
        password=hash_password("testpass123"),
        is_active=True
    )
    return create_user(user)

@pytest.fixture
def test_user_2():
    """Create a second test user"""
    email = f"testuser2_{os.getpid()}@example.com"
    
    # Check if user exists
    existing_user = get_user_by_email(email)
    if existing_user:
        return existing_user
    
    user = User(
        id=None,
        username=f"testuser2_{os.getpid()}",
        email=email,
        password=hash_password("testpass456"),
        is_active=True
    )
    return create_user(user)

@pytest.fixture
def sample_task(test_user):
    """Create a sample task"""
    task = Task(
        id=None,
        title="Test Task",
        description="This is a test task",
        completed=False,
        owner_id=test_user.id
    )
    return create_task(task)


class TestTaskCreation:
    """Test task creation"""
    
    def test_create_task_success(self, test_user):
        """Test creating a new task"""
        task = Task(
            id=None,
            title="New Task",
            description="Task description",
            completed=False,
            owner_id=test_user.id
        )
        
        created_task = create_task(task)
        
        assert created_task.id is not None
        assert created_task.title == "New Task"
        assert created_task.description == "Task description"
        assert created_task.completed is False
        assert created_task.owner_id == test_user.id
    
    def test_create_task_without_description(self, test_user):
        """Test creating a task without description"""
        task = Task(
            id=None,
            title="Task Without Description",
            description=None,
            completed=False,
            owner_id=test_user.id
        )
        
        created_task = create_task(task)
        
        assert created_task.id is not None
        assert created_task.title == "Task Without Description"
        assert created_task.description is None
        assert created_task.completed is False
    
    def test_create_completed_task(self, test_user):
        """Test creating a task that is already completed"""
        task = Task(
            id=None,
            title="Completed Task",
            description="Already done",
            completed=True,
            owner_id=test_user.id
        )
        
        created_task = create_task(task)
        
        assert created_task.completed is True


class TestTaskRetrieval:
    """Test task retrieval"""
    
    def test_get_task_by_id(self, sample_task):
        """Test retrieving a task by ID"""
        retrieved_task = get_one_task(sample_task.id)
        
        assert retrieved_task.id == sample_task.id
        assert retrieved_task.title == sample_task.title
        assert retrieved_task.description == sample_task.description
    
    def test_get_nonexistent_task(self):
        """Test retrieving a task that doesn't exist"""
        with pytest.raises(NotFound):
            get_one_task(999999)
    
    def test_get_all_tasks(self, test_user):
        """Test retrieving all tasks"""
        # Create multiple tasks
        task1 = Task(id=None, title="Task 1", description="", completed=False, owner_id=test_user.id)
        task2 = Task(id=None, title="Task 2", description="", completed=False, owner_id=test_user.id)
        
        create_task(task1)
        create_task(task2)
        
        all_tasks = get_all_tasks()
        
        assert len(all_tasks) >= 2
        assert isinstance(all_tasks, list)
        assert all(isinstance(task, Task) for task in all_tasks)
    
    def test_get_tasks_by_owner(self, test_user, test_user_2):
        """Test retrieving tasks for a specific owner"""
        # Create tasks for user 1
        task1 = Task(id=None, title="User 1 Task 1", description="", completed=False, owner_id=test_user.id)
        task2 = Task(id=None, title="User 1 Task 2", description="", completed=False, owner_id=test_user.id)
        
        # Create tasks for user 2
        task3 = Task(id=None, title="User 2 Task 1", description="", completed=False, owner_id=test_user_2.id)
        
        create_task(task1)
        create_task(task2)
        create_task(task3)
        
        # Get tasks for user 1
        user1_tasks = get_tasks_by_owner(test_user.id)
        
        # Verify only user 1's tasks are returned
        assert len(user1_tasks) >= 2
        assert all(task.owner_id == test_user.id for task in user1_tasks)
        assert all("User 1" in task.title for task in user1_tasks)


class TestTaskUpdate:
    """Test task updates"""
    
    def test_update_task_title(self, sample_task):
        """Test updating a task's title"""
        sample_task.title = "Updated Title"
        
        updated_task = modify_task(sample_task.id, sample_task)
        
        assert updated_task.title == "Updated Title"
        assert updated_task.id == sample_task.id
    
    def test_update_task_completion(self, sample_task):
        """Test marking a task as completed"""
        sample_task.completed = True
        
        updated_task = modify_task(sample_task.id, sample_task)
        
        assert updated_task.completed is True
    
    def test_update_task_description(self, sample_task):
        """Test updating a task's description"""
        sample_task.description = "Updated description"
        
        updated_task = modify_task(sample_task.id, sample_task)
        
        assert updated_task.description == "Updated description"
    
    def test_update_nonexistent_task(self, test_user):
        """Test updating a task that doesn't exist"""
        fake_task = Task(
            id=999999,
            title="Fake Task",
            description="",
            completed=False,
            owner_id=test_user.id
        )
        
        with pytest.raises(NotFound):
            modify_task(999999, fake_task)


class TestTaskDeletion:
    """Test task deletion"""
    
    def test_delete_task(self, test_user):
        """Test deleting a task"""
        # Create a task to delete
        task = Task(
            id=None,
            title="Task to Delete",
            description="",
            completed=False,
            owner_id=test_user.id
        )
        created_task = create_task(task)
        task_id = created_task.id
        
        # Delete the task
        delete_task(task_id)
        
        # Verify it's deleted
        with pytest.raises(NotFound):
            get_one_task(task_id)
    
    def test_delete_nonexistent_task(self):
        """Test deleting a task that doesn't exist"""
        with pytest.raises(NotFound):
            delete_task(999999)


class TestTaskValidation:
    """Test task data validation"""
    
    def test_task_with_empty_title(self, test_user):
        """Test that empty title is handled"""
        task = Task(
            id=None,
            title="",
            description="Description",
            completed=False,
            owner_id=test_user.id
        )
        
        # Should still create (validation can be added later)
        created_task = create_task(task)
        assert created_task.title == ""
    
    def test_task_completion_toggle(self, sample_task):
        """Test toggling task completion status"""
        # Mark as completed
        sample_task.completed = True
        updated_task = modify_task(sample_task.id, sample_task)
        assert updated_task.completed is True
        
        # Mark as incomplete
        sample_task.completed = False
        updated_task = modify_task(sample_task.id, sample_task)
        assert updated_task.completed is False


class TestTaskOwnership:
    """Test task ownership and isolation"""
    
    def test_tasks_isolated_by_user(self, test_user, test_user_2):
        """Test that users can't see each other's tasks"""
        # Create tasks for user 1
        task1 = Task(id=None, title="User 1 Private Task", description="", completed=False, owner_id=test_user.id)
        create_task(task1)
        
        # Create tasks for user 2
        task2 = Task(id=None, title="User 2 Private Task", description="", completed=False, owner_id=test_user_2.id)
        create_task(task2)
        
        # Get tasks for each user
        user1_tasks = get_tasks_by_owner(test_user.id)
        user2_tasks = get_tasks_by_owner(test_user_2.id)
        
        # Verify isolation
        user1_task_ids = [task.id for task in user1_tasks]
        user2_task_ids = [task.id for task in user2_tasks]
        
        # No overlap in task IDs
        assert len(set(user1_task_ids) & set(user2_task_ids)) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

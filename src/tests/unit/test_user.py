"""
Unit tests for User Authentication
Tests user registration, login, password hashing, and verification
"""
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.model.user import User
from backend.data.user_data import create_user, get_user_by_email, get_all_users
from backend.web.auth_routes import hash_password, verify_password
from error import Duplicate


class TestPasswordHashing:
    """Test password hashing and verification"""
    
    def test_hash_password(self):
        """Test that password hashing works"""
        password = "mySecurePassword123"
        hashed = hash_password(password)
        
        assert hashed != password
        assert ":" in hashed  # Our format is salt:hash
        assert len(hashed) > len(password)
    
    def test_verify_correct_password(self):
        """Test verifying a correct password"""
        password = "testPassword456"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_incorrect_password(self):
        """Test that incorrect password is rejected"""
        password = "correctPassword"
        wrong_password = "wrongPassword"
        hashed = hash_password(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_different_hashes_for_same_password(self):
        """Test that same password produces different hashes (due to salt)"""
        password = "samePassword"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        
        # Hashes should be different because of random salt
        assert hash1 != hash2
        
        # But both should verify correctly
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True
    
    def test_long_password(self):
        """Test that long passwords work"""
        long_password = "a" * 200
        hashed = hash_password(long_password)
        
        assert verify_password(long_password, hashed) is True
    
    def test_special_characters_in_password(self):
        """Test passwords with special characters"""
        password = "p@ssw0rd!#$%^&*()"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True


class TestUserCreation:
    """Test user creation and registration"""
    
    def test_create_user_success(self):
        """Test creating a new user"""
        email = f"newuser_{os.getpid()}@example.com"
        
        user = User(
            id=None,
            username=f"newuser_{os.getpid()}",
            email=email,
            password=hash_password("password123"),
            is_active=True
        )
        
        created_user = create_user(user)
        
        assert created_user.id is not None
        assert created_user.username == user.username
        assert created_user.email == email
        assert created_user.is_active is True
        assert created_user.password != "password123"  # Should be hashed
    
    def test_create_inactive_user(self):
        """Test creating an inactive user"""
        email = f"inactive_{os.getpid()}@example.com"
        
        user = User(
            id=None,
            username=f"inactive_{os.getpid()}",
            email=email,
            password=hash_password("password123"),
            is_active=False
        )
        
        created_user = create_user(user)
        
        assert created_user.is_active is False
    
    def test_duplicate_email(self):
        """Test that duplicate email raises an error"""
        email = f"duplicate_{os.getpid()}@example.com"
        
        user1 = User(
            id=None,
            username=f"user1_{os.getpid()}",
            email=email,
            password=hash_password("password123"),
            is_active=True
        )
        
        user2 = User(
            id=None,
            username=f"user2_{os.getpid()}",
            email=email,  # Same email
            password=hash_password("password456"),
            is_active=True
        )
        
        # First user should be created successfully
        create_user(user1)
        
        # Second user with same email should raise Duplicate error
        with pytest.raises(Duplicate):
            create_user(user2)


class TestUserRetrieval:
    """Test user retrieval operations"""
    
    def test_get_user_by_email_exists(self):
        """Test getting a user by email when user exists"""
        email = f"exists_{os.getpid()}@example.com"
        
        user = User(
            id=None,
            username=f"exists_{os.getpid()}",
            email=email,
            password=hash_password("password123"),
            is_active=True
        )
        
        created_user = create_user(user)
        retrieved_user = get_user_by_email(email)
        
        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.email == email
        assert retrieved_user.username == created_user.username
    
    def test_get_user_by_email_not_exists(self):
        """Test getting a user by email when user doesn't exist"""
        email = "nonexistent@example.com"
        
        retrieved_user = get_user_by_email(email)
        
        assert retrieved_user is None
    
    def test_get_all_users(self):
        """Test retrieving all users"""
        # Create a couple of test users
        for i in range(2):
            email = f"alluser{i}_{os.getpid()}@example.com"
            user = User(
                id=None,
                username=f"alluser{i}_{os.getpid()}",
                email=email,
                password=hash_password("password123"),
                is_active=True
            )
            create_user(user)
        
        all_users = get_all_users()
        
        assert len(all_users) >= 2
        assert isinstance(all_users, list)
        assert all(isinstance(user, User) for user in all_users)


class TestUserAuthentication:
    """Test complete authentication flow"""
    
    def test_register_and_login_flow(self):
        """Test complete registration and login"""
        email = f"loginuser_{os.getpid()}@example.com"
        plain_password = "myPassword123"
        
        # Register user
        user = User(
            id=None,
            username=f"loginuser_{os.getpid()}",
            email=email,
            password=hash_password(plain_password),
            is_active=True
        )
        
        created_user = create_user(user)
        
        # Login - simulate by getting user and verifying password
        retrieved_user = get_user_by_email(email)
        
        assert retrieved_user is not None
        assert verify_password(plain_password, retrieved_user.password) is True
        assert verify_password("wrongPassword", retrieved_user.password) is False
    
    def test_inactive_user_login(self):
        """Test that inactive users can be identified"""
        email = f"inactivelogin_{os.getpid()}@example.com"
        
        user = User(
            id=None,
            username=f"inactivelogin_{os.getpid()}",
            email=email,
            password=hash_password("password123"),
            is_active=False
        )
        
        created_user = create_user(user)
        retrieved_user = get_user_by_email(email)
        
        # Password should verify, but user is inactive
        assert verify_password("password123", retrieved_user.password) is True
        assert retrieved_user.is_active is False


class TestUserDataIntegrity:
    """Test user data integrity and validation"""
    
    def test_username_uniqueness(self):
        """Test that usernames should be unique"""
        username = f"uniqueuser_{os.getpid()}"
        
        user1 = User(
            id=None,
            username=username,
            email=f"email1_{os.getpid()}@example.com",
            password=hash_password("password123"),
            is_active=True
        )
        
        user2 = User(
            id=None,
            username=username,  # Same username
            email=f"email2_{os.getpid()}@example.com",
            password=hash_password("password456"),
            is_active=True
        )
        
        create_user(user1)
        
        # Should raise error due to unique username constraint
        with pytest.raises(Duplicate):
            create_user(user2)
    
    def test_password_stored_hashed(self):
        """Test that passwords are never stored in plain text"""
        email = f"hashtest_{os.getpid()}@example.com"
        plain_password = "plainTextPassword"
        
        user = User(
            id=None,
            username=f"hashtest_{os.getpid()}",
            email=email,
            password=hash_password(plain_password),
            is_active=True
        )
        
        created_user = create_user(user)
        retrieved_user = get_user_by_email(email)
        
        # Stored password should not be the plain text
        assert retrieved_user.password != plain_password
        # But should verify correctly
        assert verify_password(plain_password, retrieved_user.password) is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

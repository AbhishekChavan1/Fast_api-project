from backend.model.user import User
from backend.data.user_data import *
from logger import logger

# Service layer for User operations
def create_user_service(user: User) -> User:
    logger.info(f"Service: Creating user with username '{user.username}'")
    return create_user(user)

def get_user_service(user_id: int) -> User:
    logger.info(f"Service: Fetching user with ID {user_id}")
    return get_one_user(user_id)

def get_all_users_service() -> list[User]:
    logger.info("Service: Fetching all users")
    return get_all_users()

def update_user_service(user_id: int, user: User) -> User:
    logger.info(f"Service: Updating user with ID {user_id}")
    return modify_user(user_id, user)

def delete_user_service(user_id: int) -> None:
    logger.info(f"Service: Deleting user with ID {user_id}")
    delete_user(user_id)
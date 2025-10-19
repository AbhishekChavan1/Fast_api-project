from backend.model.task import Task
from backend.data.task_data import *
from logger import logger

# Service layer for Task operations
def create_task_service(task: Task) -> Task:
    logger.info(f"Service: Creating task with title '{task.title}'")
    return create_task(task)

def get_task_service(task_id: int) -> Task:
    logger.info(f"Service: Fetching task with ID {task_id}")
    return get_one_task(task_id)

def get_all_tasks_service() -> list[Task]:
    logger.info("Service: Fetching all tasks")
    return get_all_tasks()

def get_tasks_by_owner_service(owner_id: int) -> list[Task]:
    logger.info(f"Service: Fetching tasks for owner ID {owner_id}")
    return get_tasks_by_owner(owner_id)

def update_task_service(task_id: int, task: Task) -> Task:
    logger.info(f"Service: Updating task with ID {task_id}")
    return modify_task(task_id, task)

def delete_task_service(task_id: int) -> None:
    logger.info(f"Service: Deleting task with ID {task_id}")
    delete_task(task_id)



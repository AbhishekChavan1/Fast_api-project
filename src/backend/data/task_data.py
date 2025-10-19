import sqlite3
from backend.model.task import *
from error import *
from backend.data.db import conn, curs
from sqlite3 import IntegrityError
from datetime import datetime
from backend.data.data import *
from logger import logger

# CRUD operations for Task
def create_task(task: Task) -> Task:
    qry = """insert into task
        (title, description, completed, owner_id)
        values
        (:title, :description, :completed, :owner_id)"""
    params = model_to_dict_task(task)
    try:
        curs.execute(qry, params)
        conn.commit()  # Commit the transaction
        task.id = curs.lastrowid
        logger.info(f"Created task with ID: {task.id}")
        return task
    except IntegrityError as e:
        conn.rollback()
        logger.error(f"Failed to create task: {str(e)}")
        raise Duplicate(msg=f"Task creation failed: {str(e)}")
    
def get_one_task(task_id: int) -> Task:
    qry = "select * from task where id=:id"
    params = {"id": task_id}
    curs.execute(qry, params)
    row = curs.fetchone()
    if row:
        logger.info(f"Fetched task with ID: {task_id}")
        return row_to_model_task(row)        
    else:
        logger.warning(f"Task with ID {task_id} not found")
        raise NotFound(msg=f"Task {task_id} not found")
    
def get_all_tasks() -> list[Task]:
    qry = "select * from task"
    curs.execute(qry)
    logger.info("Fetched all tasks")
    return [row_to_model_task(row) for row in curs.fetchall()]

def get_tasks_by_owner(owner_id: int) -> list[Task]:
    """Get all tasks for a specific user"""
    qry = "select * from task where owner_id=:owner_id"
    params = {"owner_id": owner_id}
    curs.execute(qry, params)
    logger.info(f"Fetched tasks for owner ID: {owner_id}")
    return [row_to_model_task(row) for row in curs.fetchall()]

def delete_task(task_id: int) -> None:
    task = get_one_task(task_id)
    qry = "delete from task where id=:id"
    params = {"id": task_id}
    curs.execute(qry, params)
    conn.commit()  # Commit the transaction
    if curs.rowcount == 0:        
        logger.warning(f"Task with ID {task_id} not found")
        raise NotFound(msg=f"Task {task_id} not found")
    logger.info(f"Deleted task with ID: {task_id}")
    create_history_entry(task.id, datetime.now(), "deleted")

def modify_task(task_id: int, task: Task)  -> Task:
    qry = """update task set
             title=:title,
             description=:description,
             completed=:completed,
             owner_id=:owner_id
             where id=:id0"""
    params = {
        "title": task.title,
        "description": task.description,
        "completed": int(task.completed),
        "owner_id": task.owner_id,
        "id0": task_id}
    curs.execute(qry, params)
    conn.commit()  # Commit the transaction
    if curs.rowcount == 1:
        logger.info(f"Modified task with ID: {task_id}")
        return get_one_task(task_id)
    else:
        logger.warning(f"Task with ID {task_id} not found")
        raise NotFound(msg=f"Task {task_id} not found")
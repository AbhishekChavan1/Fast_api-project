from backend.model.task import Task
from backend.model.user import User
from backend.data.db import (conn, curs, get_db, IntegrityError)
from error import *
from logger import logger
from datetime import datetime

# Create tables if they do not exist
curs.execute("""create table if not exists
            task(
                id integer primary key autoincrement,
                title text not null,
                description text,
                completed boolean not null check (completed in (0,1)),
                owner_id integer not null)""")

curs.execute("""create table if not exists
            user(
                id integer primary key autoincrement,
                username text not null unique,
                email text,
                password text not null,
                is_active boolean not null check (is_active in (0,1)))""")

curs.execute("""create table if not exists
             history(
                 id integer primary key autoincrement,
                 task_id integer not null,
                 changed_at datetime default current_timestamp,
                 change_description text)""")

# Data conversion functions
def row_to_model_task(row: tuple) -> Task:
    id, title, description, completed, owner_id = row
    return Task(id=id, title=title, description=description,
                completed=bool(completed), owner_id=owner_id)

def model_to_dict_task(task: Task) -> dict:
    return task.model_dump()

def row_to_model_user(row: tuple) -> User:
    id, username, email, password, is_active = row
    return User(id=id, username=username, email=email,
                password=password, is_active=bool(is_active))

def model_to_dict_user(user: User) -> dict:
    return user.model_dump()

def row_to_model_history(row: tuple) -> dict:
    id, task_id, changed_at, change_description = row
    return {
        "id": id,
        "task_id": task_id,
        "changed_at": changed_at,
        "change_description": change_description
    }

def model_to_dict_history(history: dict) -> dict:
    return history

# CRUD operations for History
def create_history_entry(task_id: int, changed_at: datetime, change_description: str) -> dict:
    logger.info(f"Creating history entry for task_id: {task_id}")
    qry = """insert into history
        (task_id, changed_at, change_description)
        values
        (:task_id, :changed_at, :change_description)"""
    params = {
        "task_id": task_id,
        "changed_at": changed_at,
        "change_description": change_description
    }
    try:
        curs.execute(qry, params)
        history_id = curs.lastrowid
        return {
            "id": history_id,
            "task_id": task_id,
            "changed_at": changed_at,
            "change_description": change_description
        }
    except IntegrityError as e:
        logger.error(f"Failed to create history entry: {str(e)}")
        raise Duplicate(msg=f"History entry creation failed: {str(e)}")
    
def get_history_for_task(task_id: int) -> list[dict]:
    logger.info(f"Fetching history for task_id: {task_id}")
    qry = "select * from history where task_id=:task_id"
    params = {"task_id": task_id}
    curs.execute(qry, params)
    return [row_to_model_history(row) for row in curs.fetchall()]

import sqlite3
from backend.model.user import User
from backend.model.task import Task
from error import *
from backend.data.db import conn, curs
from sqlite3 import IntegrityError
from datetime import datetime
from backend.data.data import *
from logger import logger

def create_user(user: User) -> User:
    qry = """insert into user
        (username, email, password, is_active)
        values
        (:username, :email, :password, :is_active)"""
    params = model_to_dict_user(user)
    try:
        curs.execute(qry, params)
        conn.commit()
        user.id = curs.lastrowid
        logger.info(f"Created user with ID: {user.id}")
        return user
    except IntegrityError as e:
        conn.rollback()
        logger.error(f"Failed to create user: {str(e)}")
        raise Duplicate(msg=f"User creation failed: {str(e)}")

def get_one_user(user_id: int) -> User:
    qry = "select * from user where id=:id"
    params = {"id": user_id}
    curs.execute(qry, params)
    row = curs.fetchone()
    if row:
        logger.info(f"Fetched user with ID: {user_id}")
        return row_to_model_user(row)
    else:
        logger.warning(f"User with ID {user_id} not found")
        raise NotFound(msg=f"User {user_id} not found")

def get_all_users() -> list[User]:
    qry = "select * from user"
    curs.execute(qry)
    logger.info("Fetched all users")
    return [row_to_model_user(row) for row in curs.fetchall()]

def delete_user(user_id: int) -> None:
    qry = "delete from user where id=:id"
    params = {"id": user_id}
    curs.execute(qry, params)
    conn.commit()
    if curs.rowcount == 0:
        logger.warning(f"User with ID {user_id} not found")
        raise NotFound(msg=f"User {user_id} not found")

def modify_user(user_id: int, user: User) -> User:
    qry = """update user set
             username=:username,
             email=:email,
             password=:password,
             is_active=:is_active
             where id=:id0"""
    params = {
        "username": user.username,
        "email": user.email,
        "password": user.password,
        "is_active": int(user.is_active),
        "id0": user_id
    }
    curs.execute(qry, params)
    conn.commit()
    if curs.rowcount == 1:
        logger.info(f"Modified user with ID: {user_id}")
        return get_one_user(user_id)
    else:
        logger.warning(f"User with ID {user_id} not found")
        raise NotFound(msg=f"User {user_id} not found")

def get_user_by_email(email: str) -> User:
    """Get user by email"""
    qry = "select * from user where email=:email"
    params = {"email": email}
    curs.execute(qry, params)
    row = curs.fetchone()
    if row:
        logger.info(f"Fetched user with email: {email}")
        return row_to_model_user(row)
    else:
        logger.info(f"User with email {email} not found")
        return None
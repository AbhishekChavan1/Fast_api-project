import os
from pathlib import Path
from sqlite3 import connect, Connection, Cursor, IntegrityError
from logger import logger
conn: Connection | None = None
curs: Cursor | None = None

logger.info("Initializing database connection")
def get_db(name: str|None = None, reset: bool = False):
    """Connect to SQLite database file"""
    global conn, curs
    if conn:
        if not reset:return
        conn = None
    if not name:
        name = os.getenv("TASKM_SQLITE_DB")
        top_dir = Path(__file__).resolve().parents[1] 
        db_dir = top_dir / "db"
        db_dir.mkdir(exist_ok=True)
        db_name = "taskm.db"
        db_path = str(db_dir / db_name)
        name = os.getenv("TASKM_SQLITE_DB", db_path)
    conn = connect(name, check_same_thread=False)
    curs = conn.cursor()

get_db()
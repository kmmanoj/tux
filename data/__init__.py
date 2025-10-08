from peewee import *

from tuxos.storage.log import logger
from data.models.base import DB_DIR, DB_NAME

import os

def init_db() -> None:
    logger.info("Initializing database!")
    db_path = os.path.join(DB_DIR, DB_NAME)
    db = SqliteDatabase(db_path)
    db.connect()
    from data.models import get_tables
    db.create_tables(get_tables())
    logger.info("Database initialization complete!")
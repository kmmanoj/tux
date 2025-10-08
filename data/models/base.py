from peewee import *

import os

if not os.getenv('DATA_DIR'):
    raise Exception("DATA_DIR environment variable is not set for DB initialization!")

DB_DIR = os.path.join(os.getenv('DATA_DIR'), 'db')
DB_NAME = 'tux.db'
if not os.path.exists(DB_DIR):
    os.makedirs(DB_DIR)

db = SqliteDatabase(os.path.join(DB_DIR, DB_NAME))

class BaseModel(Model):
    class Meta:
        database = db

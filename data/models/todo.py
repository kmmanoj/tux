from peewee import *

from data.models.base import BaseModel

class Todo(BaseModel):
    uid = CharField(unique=True)
    created_at = DateTimeField()
    title = CharField()
    due_date = DateTimeField(null=True)
    urgency = TextField()


class CompletedTodo(BaseModel):
    uid = CharField(unique=True)
    created_at = DateTimeField()
    title = CharField()
    urgency = TextField()
    completed_at = DateTimeField(null=True)

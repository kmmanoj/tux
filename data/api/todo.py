from datetime import datetime
from typing import Union
from uuid import uuid4

from data.models.todo import Todo, CompletedTodo

from tuxos.storage.log import logger

class TodoStore:
    @staticmethod
    def list_todos(completed=False) -> list[Union[Todo, CompletedTodo]]:
        logger.info(f"Listing todos, completed={completed}")
        return list(
            Todo.select().order_by(Todo.due_date.asc())
        ) if not completed else list(
            CompletedTodo.select().order_by(CompletedTodo.completed_at.desc())
        )

    @staticmethod
    def list_due_today() -> list[Todo]:
        logger.info("Listing todos due today")
        def _now() -> datetime:
            return datetime.now()

        return list(
            Todo.select().where(
                (Todo.due_date.day <= _now())
            ).order_by(Todo.due_date.asc())
        )

    @staticmethod
    def create(title: str, due_date: datetime | None, urgency: str) -> Todo:
        logger.info(f"Creating todo: {title}")
        if not title:
            raise ValueError("Title is required.")
        todo = Todo.create(uid=uuid4(), created_at=datetime.now(), title=title, due_date=due_date, urgency=urgency)
        logger.info(f"Todo created with uid: {todo.uid}")
        return todo

    @staticmethod
    def get_by_uid(uid: str) -> Union[Todo, None]:
        logger.info(f"Fetching todo with uid: {uid}")
        return Todo.get_or_none(uid=uid)
        
    @staticmethod
    def delete(uid: str) -> None:
        logger.info(f"Deleting todo with uid: {uid}")
        todo = Todo.get_or_none(uid=uid)
        if todo:
            logger.info(f"Todo found. Deleting todo with uid: {uid}")
            todo.delete_instance()
        return None

    @staticmethod
    def update(uid: str, title: str | None = None, due_date: datetime | None = None, urgency: str | None = None) -> None:
        logger.info(f"Updating todo with uid: {uid}")
        todo = Todo.get_or_none(uid=uid)
        if not todo:
            return None
        if title is not None:
            logger.info(f"Updating title for todo with uid: {uid}")
            todo.title = title
        if due_date is not None:
            logger.info(f"Updating due_date for todo with uid: {uid}")
            todo.due_date = due_date
        if urgency is not None:
            logger.info(f"Updating urgency for todo with uid: {uid}")
            todo.urgency = urgency
        todo.save()
        return None

    @staticmethod
    def mark_completed(uid: str) -> None:
        todo = Todo.get_or_none(uid=uid)
        if not todo:
            return None
        todo.save()

        completed_todo = CompletedTodo(
            uid=todo.uid,
            created_at=todo.created_at,
            title=todo.title,
            urgency=todo.urgency,
            completed_at=datetime.now()
        )
        completed_todo.save()
        todo.delete_instance()
        return None
from pydantic import BaseModel, Field
from typing import Type
from langchain_core.tools import BaseTool
from datetime import datetime

import dateparser

from data.api.todo import TodoStore
from tuxos.storage.log import logger
from tuxos.storage.config import Feature
from data.models.todo import Todo, CompletedTodo

''' Input Types '''
class AddTodoInput(BaseModel):
    title: str = Field(description="Title of the todo task", examples=["Finish the report", "Buy groceries", "Call mom"])
    due_date: str | None = Field(default=None, description="Due date of the todo task. If not specified, it will be set to today.", examples=["2023-10-15", "tomorrow", "next Monday"])
    what_happens_if_not_done: str | None = Field(default=None, description="Specifies why should this todo be done and what happens if the task is not done. It is used as a metric for prioritization.", examples=["Failing to do this will result in missing the project deadline and losing marks.", "I won't have food to eat otherwise", "It's been a while since we last spoke"])
    confirmed_by_human: bool = Field(description="Is this action confirmed by human?")

class MarkTaskCompletedInput(BaseModel):
    task_id: str = Field(description="The ID of the todo to mark as completed.", examples=["123e4567-e89b-12d3-a456-426614174000"])
    confirmed_by_human: bool = Field(description="Is this action confirmed by human?")

class DeleteTaskInput(BaseModel):
    task_id: str = Field(description="The ID of the todo to delete.", examples=["123e4567-e89b-12d3-a456-426614174000"])
    confirmed_by_human: bool = Field(description="Is this action confirmed by human?")

class UpdateTodoInput(BaseModel):
    task_id: str = Field(description="The ID of the todo to update.", examples=["123e4567-e89b-12d3-a456-426614174000"])
    title: str | None = Field(default=None, description="The new title of the todo.")
    due_date: str | None = Field(default=None, description="The new due date of the todo.")
    what_happens_if_not_done: str | None = Field(default=None, description="The new what happens if not done of the todo.")
    confirmed_by_human: bool = Field(description="Is this action confirmed by human?")

'''' APIs '''
class ListCompletedTool(BaseTool):
    name: str = "list_completed_todos"
    description: str = (
        "List all completed todos."
    )
    args_schema: Type[BaseModel] = None

    def _run(self) -> str:
        todos = TodoStore.list_todos(completed=True)
        if not todos:
            return "~ No completed todos found. ~"
        todo: CompletedTodo = None
        response = 'Today\'s date is ' + str(datetime.now().date()) + '\n\n'
        response += 'Here is the list of Completed Todos: \n'
        for todo in todos:
            response += f"* {todo.title} - Completed at {str(todo.completed_at.date())}\n"
        return response

class ListPendingTool(BaseTool):
    name: str = "list_pending_todos"
    description: str = (
        "List all pending todos."
    )
    args_schema: Type[BaseModel] = None

    def _run(self) -> str:
        todos = TodoStore.list_todos(completed=False)
        if not todos:
            return "~ No pending todos found. ~"
        response = 'Today\'s date is ' + str(datetime.now().date()) + '\n\n'
        response += 'Here is the list of Pending Todos: \n'
        for todo in todos:
            response += f"* {todo.title} - Due on {str(todo.due_date.date())}\n"
        return response

class GetTaskIDNameTool(BaseTool):
    name: str = "get_task_id_to_name_mapping"
    description: str = (
        "Get mapping of the task name to its ID. The ID of the task could be used to mark it as complete, update it or delete it."
    )
    args_schema: Type[BaseModel] = None

    def _run(self) -> str:
        todos = TodoStore.list_todos()
        if not todos:
            return "~ No todos found. ~"
        return "\n".join([f"{todo.id} - {todo.title}" for todo in todos])

class AddTodoTool(BaseTool):
    name: str = "add_todo"
    description: str = (
        "Add a new todo, where it has a title, due date and what happens if not done.\n\n"
    )
    args_schema: Type[BaseModel] = AddTodoInput

    def _run(self, title: str, due_date: str | None = None, what_happens_if_not_done: str | None = None, confirmed_by_human: bool = False) -> str:
        due_date = dateparser.parse(due_date)
        if due_date is None:
            due_date = datetime.now().date()
        else:
            due_date = due_date.date()
        if what_happens_if_not_done is None:
            what_happens_if_not_done = "Not much, but I should do it anyway."
        if not confirmed_by_human:
            return f"Are you sure you want to add the todo: {title} with due date: {due_date} and consequence: {what_happens_if_not_done}?"
        todo = TodoStore.create(title, due_date, what_happens_if_not_done)
        return f"Todo added with ID: {todo.uid}"

class MarkTaskCompletedTool(BaseTool):
    name: str = "mark_task_completed"
    description: str = (
        "Mark a todo as completed."
    )
    args_schema: Type[BaseModel] = MarkTaskCompletedInput

    def _run(self, task_id: str, confirmed_by_human: bool = False) -> str:
        if not confirmed_by_human:
            task = TodoStore.get_by_uid(task_id)
            return f"Are you sure you want to mark '{task.title}' as complete?"
        TodoStore.mark_task_completed(task_id)
        return f"Task with ID {task_id} has been marked as complete."

class UpdateTodoTool(BaseTool):
    name: str = "update_todo"
    description: str = (
        "Update a todo's title, due date or what happens if not done."
    )
    args_schema: Type[BaseModel] = UpdateTodoInput

    def _run(self, task_id: str, title: str | None = None, due_date: str | None = None, what_happens_if_not_done: str | None = None, confirmed_by_human: bool = False) -> str:
        if not confirmed_by_human:
            task = TodoStore.get_by_uid(task_id)
            changes = []
            if title:
                changes.append(f"title to '{title}'")
            if due_date:
                changes.append(f"due date to '{due_date}'")
            if what_happens_if_not_done:
                changes.append(f"consequence to '{what_happens_if_not_done}'")
            if not changes:
                return "No changes specified."
            changes_str = ", ".join(changes)
            return f"Are you sure you want to update the todo: {task.title} to change {changes_str}?"
        TodoStore.update(task_id, title, due_date, what_happens_if_not_done)
        return f"Task with ID {task_id} has been updated."

class DeleteTodoTool(BaseTool):
    name: str = "delete_todo"
    description: str = (
        "Delete a todo."
    )
    args_schema: Type[BaseModel] = DeleteTaskInput

    def _run(self, task_id: str, confirmed_by_human: bool = False) -> str:
        if not confirmed_by_human:
            task = TodoStore.get_by_uid(task_id)
            return f"Are you sure you want to delete the todo: {task.title}?"
        TodoStore.delete(task_id)
        return f"Task with ID {task_id} has been deleted."

class TodoTools:
    @staticmethod
    def get_system_prompt() -> str:
        if not Feature.evaluate("ai/tools/todo"):
            return ""

    @staticmethod
    def get_tools() -> list[BaseTool]:
        if not Feature.evaluate("ai/tools/todo"):
            return []
        return [
            ListCompletedTool(),
            ListPendingTool(),
            GetTaskIDNameTool(),
            AddTodoTool(),
            MarkTaskCompletedTool(),
            UpdateTodoTool(),
            DeleteTodoTool()
        ]
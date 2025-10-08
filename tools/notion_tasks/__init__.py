from pydantic import BaseModel
from typing import Type
from langchain_core.tools import BaseTool
from datetime import datetime

from tuxos.storage.log import logger
from tuxos.storage.config import Feature, Settings

from tuxos.net.notion import NotionAPI, NotionHelper 

''' Input Types '''
pass

'''' APIs '''
class ListPersonalTasksTool(BaseTool):
    name: str = "list_personal_tasks"
    description: str = (
        "List all personal tasks"
    )
    args_schema: Type[BaseModel] = None

    def _run(self) -> str:
        notion = NotionAPI()
        database_id = Settings.get("notion/db_id/tasks/personal")
        logger.info(f"Listing personal tasks from Notion DB: {database_id}")
        response = notion.read_db(database_id=database_id, filter={
            "property": "Status",
            "status": {
                "does_not_equal": "Done"
            }
        })
        tasks = response.get('results', [])
        if not tasks:
            return "~ No personal tasks found. ~"
        response_str = 'Here is the list of Personal Tasks: \n'
        response_str += NotionHelper.parse_tasks(tasks, template="* '{title}' - Status: {status}, Priority: {priority}, Due: {due_date} (Due in: {due_in}). Note: {last_update}\n")
        return response_str

class ListWorkTasksTool(BaseTool):
    name: str = "list_work_tasks"
    description: str = (
        "List all work tasks"
    )
    args_schema: Type[BaseModel] = None

    def _run(self) -> str:
        notion = NotionAPI()
        database_id = Settings.get("notion/db_id/tasks/work")
        logger.info(f"Listing work tasks from Notion DB: {database_id}")
        response = notion.read_db(database_id=database_id, filter={
            "property": "Status",
            "status": {
                "does_not_equal": "Done"
            }
        })
        tasks = response.get('results', [])
        if not tasks:
            return "~ No work tasks found. ~"
        response_str = 'Here is the list of Work Tasks: \n'
        response_str += NotionHelper.parse_tasks(tasks, template="* '{title}' - Status: {status}, Priority: {priority}, Due: {due_date} (Due in: {due_in}). Note: {last_update}\n")
        return response_str

class ListPersonalGoalsTool(BaseTool):
    name: str = "list_personal_goals"
    description: str = (
        "List all personal goals"
    )
    args_schema: Type[BaseModel] = None

    def _run(self) -> str:
        notion = NotionAPI()
        database_id = Settings.get("notion/db_id/goals/personal")
        logger.info(f"Listing goals from Notion DB: {database_id}")
        response = notion.read_db(database_id=database_id)
        goals = response.get('results', [])
        if not goals:
            return "~ No goals found. ~"
        response_str = 'Here is the list of Goals: \n'
        response_str += NotionHelper.parse_goals(goals, template="* '{title}' - {progress} % Complete\n")
        return response_str

class ListWorkGoalsTool(BaseTool):
    name: str = "list_work_goals"
    description: str = (
        "List all work goals"
    )
    args_schema: Type[BaseModel] = None

    def _run(self) -> str:
        notion = NotionAPI()
        database_id = Settings.get("notion/db_id/goals/work")
        logger.info(f"Listing goals from Notion DB: {database_id}")
        response = notion.read_db(database_id=database_id)
        goals = response.get('results', [])
        if not goals:
            return "~ No goals found. ~"
        response_str = 'Here is the list of Goals: \n'
        response_str += NotionHelper.parse_goals(goals, template="* '{title}' - {progress} % Complete\n")
        return response_str

class NotionTasksTools:
    @staticmethod
    def get_system_prompt() -> str:
        if not Feature.evaluate("ai/tools/notion"):
            return ""
        return (
            "Follow the below instructions to when responding to queries related to tasks and goals:\n"
            "1. For personal tasks and work tasks, respond with the format:  * *<Task name>* - *<status>*, *<priority>*, *<due date> (<due_in>)*\n"
            "2. For personal goals and work goals, respond with the format:  * *<Goal name>* - *<progress> %* Complete\n"
        )

    @staticmethod
    def get_tools() -> list[BaseTool]:
        if not Feature.evaluate("ai/tools/notion"):
            return []
        return [
            ListPersonalTasksTool(),
            ListWorkTasksTool(),
            ListPersonalGoalsTool(),
            ListWorkGoalsTool(),
        ]

from notion_client import Client
from datetime import datetime

from tuxos.storage.config import Secret
from tuxos.storage.log import logger


'''helper functions'''
class NotionHelper:
    @staticmethod
    def get_status(status: str) -> str:
        if status in ['Not Started', 'No status']:
            return 'To Do'
        elif status in ['In Progress']:
            return 'In Progress'
        elif status in ['Completed']:
            return 'Done'
        return status

    @staticmethod
    def get_priority(priority: str) -> str:
        if priority in ['Could do', 'No priority']:
            return 'Low'
        elif priority in ['Should do']:
            return 'Medium'
        elif priority in ['DO IT NOW!']:
            return 'High'
        return priority

    @staticmethod
    def recursive_get(json_data, keys, default=None):
        if not isinstance(json_data, dict) and not isinstance(json_data, list):
            return json_data
        if len(keys) == 0:
            return json_data
        sub_json_data = json_data
        key = keys[0]
        if isinstance(key, int) and isinstance(sub_json_data, list):
            if key < 0 or key >= len(sub_json_data):
                logger.debug(f"Invalid list index: {key} for list of size {len(sub_json_data)}")
                logger.debug(f"JSON data: {sub_json_data}")
                return default
            sub_json_data = sub_json_data[key]
        elif isinstance(key, str) and isinstance(sub_json_data, dict):
            if key not in sub_json_data:
                logger.debug(f"Key '{key}' not found in JSON data: {sub_json_data}")
                logger.debug(f"JSON data: {sub_json_data}")
                return default
            sub_json_data = sub_json_data[key]
        else:
            logger.debug(f"Key type mismatch or invalid structure for key: {key} in JSON data: {sub_json_data}")
            logger.debug(f"JSON data: {sub_json_data}")
            return default
        return NotionHelper.recursive_get(sub_json_data, keys[1:], default)

    @staticmethod
    def parse_tasks(tasks, template) -> str:
        response_str = ""
        logger.debug(f"Parsing {len(tasks)} tasks.")
        logger.debug(f"Eg: {tasks[0] if tasks else 'No tasks'}")
        for task in tasks:
            logger.debug(f"Task: {task}")
            task_id = NotionHelper.recursive_get(task, ['id'], 'No ID')
            goal_id = NotionHelper.recursive_get(task, ['properties', 'Goal', 'relation', 0, 'id'], 'No Goal ID')
            title = NotionHelper.recursive_get(task, ['properties', 'Task name', 'title', 0, 'text', 'content'], 'No title')
            due_date = NotionHelper.recursive_get(task, ['properties', 'Due date', 'date', 'start'], str(datetime.now().date()))
            if not due_date:
                due_date = str(datetime.now().date())
            due_date = datetime.fromisoformat(due_date).strftime('%A %b %d')
            due_in = NotionHelper.recursive_get(task, ['properties', 'Days to Due', 'formula', 'number'], 0)
            due_in = f'{due_in} in days' if due_in >= 0 else f'{-due_in} days ago'

            status = NotionHelper.recursive_get(task, ['properties', 'Status', 'status', 'name'], 'No status')
            status = NotionHelper.get_status(status)

            priority = NotionHelper.recursive_get(task, ['properties', 'Priority', 'select', 'name'], 'No priority')
            priority = NotionHelper.get_priority(priority)

            last_update = NotionHelper.recursive_get(task, ['properties', 'Note', 'rich_text', 0, 'plain_text'], 'N/A')

            response_str += template.format(
                title=title,
                status=status,
                priority=priority,
                due_date=due_date,
                due_in=due_in,
                last_update=last_update,
                goal_id=goal_id,
                task_id=task_id
            ) + "\n"
        return response_str

    @staticmethod
    def parse_goals(goals, template) -> str:
        response_str = ""
        logger.debug(f"Parsing {len(goals)} goals.")
        logger.debug(f"Eg: {goals[0] if goals else 'No goals'}")
        for goal in goals:
            goal_id = NotionHelper.recursive_get(goal, ['id'], 'No ID')
            title = NotionHelper.recursive_get(goal, ['properties', 'Goal name', 'title', 0, 'text', 'content'], 'No title')
            progress = NotionHelper.recursive_get(goal, ['properties', 'Progress', 'formula', 'number'], 0) * 100
            response_str += template.format(
                title=title,
                progress=progress,
                goal_id=goal_id
            ) + "\n"
        return response_str
       

class NotionAPI:
    def __init__(self):
        self.client = Client(auth=Secret.get("notion/token"))
    
    def read_db(self, database_id: str, **kwargs) -> dict:
        return self.client.databases.query(database_id=database_id, **kwargs)

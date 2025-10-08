from langchain_ollama import ChatOllama
from typing import Generator
from datetime import datetime

from commands.base import BaseCommand
from tuxos.storage.config import Settings
from tuxos.storage.log import logger
from tuxos.net.notion import NotionAPI, NotionHelper

class FocusCommand(BaseCommand):

    def handle(self, text: str, **kwargs) -> Generator[str, None, None]:
        try:
            n = int(text.strip())
        except (ValueError, TypeError):
            n = 3
        notion_api = NotionAPI()
        model = ChatOllama(model=Settings.get('ai/model'), host=Settings.get('ai/host'))
        prompt_template = (
            '## CONTEXT\n'
            'You are a personal assistant that helps the user decide what should their top ' + str(n) + ' focus tasks be for the day given their goals and tasks.\n'
            'Today is ' + datetime.now().strftime("%A %B %d %Y") + '.\n'
            '\n'
            '## DESCRIPTION\n'
            'Each task has a title, goal id, status of the task, priority of the task, due date, days to due'
             ' and a note that either depicts the consequence of not doing the task, or why is the task important.\n'
            'Each goal has a id, title and a progress percentage.\n'
            '\n'
            '## TASK\n'
            'Given the following goals and tasks, help the user decide what should their top ' + str(n) + ' focus tasks be for the day and why.\n'
            'Make sure to consider the priority, status, due date, days to due, and the note while making the decision.\n'
            'If there are no tasks, respond with a message indicating that there are no tasks to focus on.\n'
            '\n'
            '## PROCESS\n'
            '1. Initially, choose about ' + str(n*2) + ' tasks that you think are important to be done today.\n'
            '2. For each task identified, think about what bad and how bad can happen if the task is not done today.'
                'Additionally, use the goal\'s criticality, priority of the task, and due date to help you decide how important the task is.\n'
            '3. Then, prioritize the tasks based on the potential consequences of not completing them.\n'
            '4. After doing so, compare one task with another and decide which one is more important to be done today.\n'
            '5. Finally, select the top ' + str(n) + ' tasks that you believe are the most critical for the user to focus on today.\n'
            '6. For each task selected, provide a brief explanation of why it was chosen, focusing on the potential negative outcomes of not completing it.\n'
            '7. If no tasks are available, respond with a message indicating that there are no tasks to focus on.\n'
            '\n'
            '## DATA\n'
            '### Goals:\n'
            '{goals}'
            '\n'
            '### Tasks:\n'
            '{tasks}'
        )
        # f"* '{title}' - Status: {status}, Priority: {priority}, Due: {due_date} (Due in: {due_in}). Note: {last_update}\n"

        def get_focus(zone: str):
            goals = notion_api.read_db(Settings.get(f'notion/db_id/goals/{zone}'))
            goals = goals.get('results', [])
            tasks = notion_api.read_db(Settings.get(f'notion/db_id/tasks/{zone}'), filter={
                "property": "Status",
                "status": {
                    "does_not_equal": "Done"
                }
            })
            tasks = tasks.get('results', [])
            goals_str = NotionHelper.parse_goals(
                goals
                , "* Goal ID: {goal_id}, Title: '{title}', Progress: {progress} % Complete"
            )
            tasks_str = NotionHelper.parse_tasks(
                tasks,
                "* Task ID: {task_id}, Title: '{title}', Goal ID: {goal_id}, Status: {status}, Priority: {priority}, Due: {due_date} (Due in: {due_in}). Note: '{last_update}'"
            )
            prompt = prompt_template.format(
                goals=goals_str,
                tasks=tasks_str
            )
            logger.debug(f'{zone} Focus Prompt: {prompt}')
            response = model.invoke(prompt).content
            return response.split('</think>')[-1].strip()

        personal_focus = get_focus('personal')
        if personal_focus:
            response = "Personal Focus Tasks:\n" + personal_focus + "\n\n"
            yield response

        work_focus = get_focus('work')
        if work_focus:
            yield "Work Focus Tasks:\n" + work_focus + "\n\n"

        if not personal_focus and not work_focus:
            yield "You have no tasks to focus on today. Enjoy your day!"

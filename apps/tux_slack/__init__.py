from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from commands.base import BaseCommand
from tuxos.storage.config import Secret
from tuxos.storage.log import logger
from data import init_db

from apps.tux_slack.tux import TuxAPI

from commands import CommandFactory, CommandType

tux_api = TuxAPI()
app = App(token=Secret.get('slack/token/bot'))

def is_bot_message(event):
    is_bot_message = 'subtype' in event and event['subtype'] == 'bot_message'
    if is_bot_message:
        logger.debug('Ignoring bot message.')
    return is_bot_message

def is_my_message(event):
    is_my_message = event.get('user') == Secret.get('slack/user/id') and event.get('channel') == Secret.get('slack/user/tux_channel')
    if not is_my_message:
        logger.debug('Ignoring message not from my user or channel.')
    return is_my_message

def is_message_empty(event):
    text = event.get('text', '').strip()
    is_empty = text == ''
    if is_empty:
        logger.debug('Ignoring empty message.')
    return is_empty

##################
# Event handlers
##################

@app.event('message')
def handle_message(event, say):
    logger.debug(f'Event received: {event}')
    if is_bot_message(event) or \
        not is_my_message(event) or \
        is_message_empty(event):
        return
    tux_api.handle(event.get('text'), say)

@app.command('/reset')
def reset_command(ack, respond):
    ack()
    try:
        reset_command: BaseCommand = CommandFactory(CommandType.RESET)
        for response in reset_command.handle('', tux_api=tux_api):
            respond(response)
    except Exception as e:
        logger.error(f"Error handling /reset command: {e}")
        respond(str(e))

@app.command('/focus')
def focus_command(ack, respond, body):
    ack()
    try:
        respond('Finding your top focus tasks for today...')
        focus_command: BaseCommand = CommandFactory(CommandType.FOCUS)
        for response in focus_command.handle(body.get('text')):
            tux_api.send_message(response)
    except Exception as e:
        logger.error(f"Error handling /focus command: {e}")
        tux_api.send_message(str(e))

@app.command('/feature')
def feature_command(ack, respond, body):
    ack()
    try:
        feature_flag_command: BaseCommand = CommandFactory(CommandType.FEATURE_FLAG)
        for response in feature_flag_command.handle(body.get('text'), tux_api=tux_api):
            respond(response)
    except Exception as e:
        logger.error(f"Error handling /feature command: {e}")
        respond(str(e))

@app.command('/todo')
def todo_command(ack, respond, body):
    ack()
    try:
        todo_command: BaseCommand = CommandFactory(CommandType.TODO)
        for response in todo_command.handle(body.get('text'), tux_api=tux_api):
            respond(response)
    except Exception as e:
        logger.error(f"Error handling /todo command: {e}")
        respond(str(e))

class Tux:
    @staticmethod
    def start():
        init_db()
        tux_api.greet()
        handler = SocketModeHandler(app, Secret.get('slack/token/app'))
        handler.start()

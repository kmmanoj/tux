from slack_bolt import App

from tuxos.storage.log import logger
from tuxos.storage.config import Secret

class SlackAPI:
    def __init__(self):
        app = App(token=Secret.get('slack/token/bot'))
        self.slack_client = app.client

    def send_message(self, channel: str, text: str):
        text = text.replace('**', '*').replace('__', '_')
        response = self.slack_client.chat_postMessage(channel=channel, text=text, mrkdwn=True)
        if response['ok']:
            logger.info(f'Message sent to {channel}')
        else:
            logger.error(f'Failed to send message to {channel}: {response["error"]}')
        
    def send_blocks(self, channel, blocks):
        response = self.slack_client.chat_postMessage(channel=channel, blocks=blocks)
        if response['ok']:
            logger.info(f'Blocks sent to {channel}')
        else:
            logger.error(f'Failed to send blocks to {channel}: {response["error"]}')
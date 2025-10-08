from tuxos.net.slack import SlackAPI
from tuxos.storage.config import Secret

class Cron:
    def __init__(self):
        self.slack_api = SlackAPI()

    def should_run(self):
        return Exception("should_run() function is not implemented")

    def update_next_run(self):
        return Exception("update_next_run() function is not implemented")

    def _make_tux_say(self, text: str) -> None:
        self.slack_api.send_message(Secret.get('slack/user/tux_channel'), text)

    def run(self):
        return Exception("run() function is not implemented")
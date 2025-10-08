from tuxos.net.slack import SlackAPI
from agents.tux_chat import TuxAIChatAgent
from tuxos.storage.config import Secret
import threading
import ctypes

class TuxAPI:
    def __init__(self):
        self.user_id = Secret.get('slack/user/id')
        self.channel = Secret.get('slack/user/tux_channel')
        self.slack_api = SlackAPI()
        self.ai = TuxAIChatAgent()

    def try_send_after_delay(self, message='Still working on it ...', delay=10):
        def delayed_send():
            threading.Event().wait(delay)
            self.slack_api.send_message(self.channel, message)

        thread = threading.Thread(target=delayed_send)
        thread.daemon = True
        thread.start()
        return thread
    
    def __kill_thread(self, thread):
        if thread.is_alive():
            try:
                ctypes.pythonapi.PyThreadState_SetAsyncExc(
                    ctypes.c_long(thread.ident),
                    ctypes.py_object(SystemExit)
                )
            except Exception:
                pass

    def handle(self, message, say):

        delay_thread = self.try_send_after_delay()
        try:
            response = self.ai.get_response(message)
        except Exception as e:
            response = f"Oops! {str(e)}"

        self.__kill_thread(delay_thread)
        self.slack_api.send_message(self.channel, response)
    
    def reset_state(self):
        self.ai.reset_state()

    def greet(self):
        greeting = "Hello! I'm Tux, your friendly assistant. How can I help you today?"
        self.slack_api.send_message(self.channel, greeting)
    
    def send_message(self, message):
        self.slack_api.send_message(self.channel, message)

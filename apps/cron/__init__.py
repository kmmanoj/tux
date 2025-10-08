from time import sleep, time
from datetime import datetime

from data import init_db
from tuxos.net.slack import SlackAPI
from tuxos.storage.log import logger
from tuxos.storage.config import Secret, Feature

from crons import IAmAliveCron

crons = [
    IAmAliveCron()
]

class Crons:
    @staticmethod
    def start():
        logger.info("Starting cron jobs ...")
        init_db()
        slack_api = SlackAPI()

        logger.info("Waiting till 0 seconds ...")
        sleep(60 - datetime.now().second)

        while True:
            logger.info(f"Running cron jobs for - {datetime.now().ctime()}")

            start_time = time()
            for cron in crons:
                if cron.should_run():
                    cron.run()
                    cron.update_next_run()
            end_time = time()

            time_left = 60 - datetime.now().second
            if end_time - start_time > 60:
                logger.warning(f"Cron jobs took too long to execute: {int(end_time - start_time)} seconds!!!")
                if Feature.evaluate("cron/notify_long_execution"):
                    slack_api.send_message(
                        Secret.get('slack/user/tux_channel'),
                        "Cron jobs took too long to execute: " + str(int(end_time - start_time)) + " seconds!!!"
                    )
            sleep(time_left)

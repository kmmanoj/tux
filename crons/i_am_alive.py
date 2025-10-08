from tuxos.storage.log import logger
from tuxos.storage.health import Health
from tuxos.storage.config import Feature

from crons.base import Cron

from time import time

class IAmAliveCron(Cron):
    def should_run(self):
        if not Feature.evaluate("cron/alive"):
            logger.info("I am alive feature is disabled.")
            return False

        next_reminder = Health.get_next_check()
        if next_reminder > time():
            return False
        return True

    def update_next_run(self):
        Health.ack_healthy()

    def run(self):
        logger.info("Running I am alive ")
        self._make_tux_say("I am alive! -Tux")

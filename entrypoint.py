from tuxos.storage.log import logger
from apps.tux_slack import Tux
from apps.cron import Crons

import os

app = os.environ.get('APP_NAME')

if app == 'tux-slack':
    logger.info("Starting Tux Slack App ...")
    Tux.start()
elif app == 'tux-cron':
    logger.info("Starting Tux Cron App ...")
    Crons.start()
else:
    logger.warning("Unknown app name: %s", app)

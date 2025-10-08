from tuxos.storage.log import logger

import json
import os
import random
import time

if not os.getenv('DATA_DIR'):
    raise Exception("DATA_DIR env not set!")
CONFIG_ROOT_DIR = os.path.join(os.getenv('DATA_DIR'), 'config')
if not os.path.exists(CONFIG_ROOT_DIR):
    raise Exception(f"Config root dir not found in {CONFIG_ROOT_DIR}!")

class Health:
    @staticmethod
    def get_next_check() -> int:
        logger.debug("Health - get_next_check")
        filepath = os.path.join(CONFIG_ROOT_DIR, "health.json")
        if not os.path.exists(filepath):
            raise Exception(f"Health: {filepath} not found!")
        with open(filepath, "r") as f:
            content = json.loads(f.read())
            return content["next_check"]

    @staticmethod
    def ack_healthy() -> None:
        logger.debug("Health - ack_healthy")
        filepath = os.path.join(CONFIG_ROOT_DIR, "health.json")
        if not os.path.exists(filepath):
            raise Exception(f"Health: {filepath} not found!")
        with open(filepath, "w") as f:
            content = dict(
                last_seen=time.time(),
                next_check=time.time() + random.randint(1,5) * 60.0,
            )
            f.write(json.dumps(content, indent=4))
    
    @staticmethod
    def reset() -> None:
        logger.debug("Health - reset")
        filepath = os.path.join(CONFIG_ROOT_DIR, "health.json")
        if not os.path.exists(filepath):
            raise Exception(f"Health: {filepath} not found!")
        with open(filepath, "w") as f:
            content = dict(
                last_seen=0.0,
                next_check=0.0,
            )
            f.write(json.dumps(content, indent=4))


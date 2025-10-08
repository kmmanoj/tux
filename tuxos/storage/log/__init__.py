from logging.handlers import RotatingFileHandler

import logging
import os


if not os.getenv('DATA_DIR'):
    raise Exception("DATA_DIR environment variable is not set for logging configuration")

LOG_DIR = os.path.join(os.getenv('DATA_DIR'), 'logs')
LOG_LEVEL = logging.INFO

def get_logger():
    # Get a logger instance
    logging_instance = logging.getLogger(__name__)
    logging_level = LOG_LEVEL

    # Configure basic logging (optional, for simple cases)
    logging.basicConfig(level=logging_level, format='%(asctime)s - %(levelname)s - %(message)s')
    os.makedirs(LOG_DIR, exist_ok=True)
    log_file = os.path.join(LOG_DIR, 'tux.log')

    file_handler = RotatingFileHandler(log_file, maxBytes=5*1024*1024, backupCount=5)
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logging_instance.addHandler(file_handler)
    return logging_instance

logger = get_logger()
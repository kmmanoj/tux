from typing import Any

from tuxos.storage.log import logger

import json
import os

if not os.getenv('DATA_DIR'):
    raise Exception("DATA_DIR env not set!")
CONFIG_ROOT_DIR = os.path.join(os.getenv('DATA_DIR'), 'config')
if not os.path.exists(CONFIG_ROOT_DIR):
    raise Exception(f"Config root dir not found in {CONFIG_ROOT_DIR}!")

def _get(what: str, key: str, filename: str) -> Any:
    logger.debug(f"Fetching {what} {key} from {filename}")
    key = key.split('/') if key != '' else []
    filepath = os.path.join(CONFIG_ROOT_DIR, filename)
    if not os.path.exists(filepath):
        raise Exception(f'Config: {filepath} not found!')
    with open(filepath, "r") as f:
        content = json.loads(f.read())
        for level_key in key:
            if type(content) is dict:
                content = content.get(level_key)
            elif type(content) is list:
                try:
                    content = content[int(level_key)]
                except Exception:
                    raise Exception(f"Bad {level_key} in {key} not found!")
            if content is None:
                raise Exception(f'Config: {what} {key} not found!')
        return content

class Settings:
    @staticmethod
    def get(key: str) -> Any:
        return _get("Setting", key, "settings.json")

class Feature:
    @staticmethod
    def evaluate(key: str) -> bool:
        return _get("Feature", key, "features.json")

    @staticmethod
    def list_all() -> dict:
        def helper(d, prefix=''):
            items = {}
            for k, v in d.items():
                if isinstance(v, dict):
                    items.update(helper(v, prefix + k + '/'))
                else:
                    items[prefix + k] = v
            return items
        all_features = _get("Feature", "", "features.json")
        return helper(all_features)

    @staticmethod
    def set(key: str, value: bool) -> bool:
        # hacky solution
        all_features = Feature.list_all()

        if key not in all_features:
            raise Exception(f"Feature {key} not found!")
        all_features[key] = value

        content = {}
        for k, v in all_features.items():
            parts = k.split('/')
            current = content
            for part in parts[:-1]:
                current = current.setdefault(part, {})
            current[parts[-1]] = v

        filepath = os.path.join(CONFIG_ROOT_DIR, "features.json")
        with open(filepath, "w") as f:
            f.write(json.dumps(content, indent=4))
        return True

class Secret:
    @staticmethod
    def get(key: str) -> str:
        return _get("Secret", key, "secrets.json")

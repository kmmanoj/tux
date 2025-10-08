from typing import Generator

from apps.tux_slack.tux import TuxAPI
from commands.base import BaseCommand

class ResetCommand(BaseCommand):
    def handle(self, text, **kwargs) -> Generator[str, None, None]:
        tux_api: TuxAPI = kwargs.get('tux_api')
        if not tux_api:
            raise Exception("Code error: tux_api is required for ResetCommand")
        tux_api.reset_state()
        yield "State has been reset."
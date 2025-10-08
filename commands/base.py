from typing import Generator

class BaseCommand:
    def handle(self, text, **kwargs) -> Generator[str, None, None]:
        raise NotImplementedError("Subclasses should implement this!")

class NotImplementedCommand(BaseCommand):
    def handle(self, text, **kwargs) -> Generator[str, None, None]:
        yield "This command is not implemented yet."
from commands.base import NotImplementedCommand
from commands.feature_flag import FeatureFlagCommand
from commands.reset import ResetCommand
from commands.focus import FocusCommand

class CommandType:
    FEATURE_FLAG = 'feature_flag'
    TODO = 'todo'
    RESET = 'reset'
    FOCUS = 'focus'

def CommandFactory(command_name):
    commands = {
        CommandType.FEATURE_FLAG: FeatureFlagCommand,
        CommandType.TODO: NotImplementedCommand,
        CommandType.RESET: ResetCommand,
        CommandType.FOCUS: FocusCommand,
    }
    command_class = commands.get(command_name)
    if command_class:
        return command_class()
    else:
        raise ValueError(f"Unknown command: {command_name}")
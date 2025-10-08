from typing import Dict, List
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from tuxos.storage.log import logger


class ConfirmationMessage:
    def __init__(
            self,
            content: str,
            tool_call_id: str,
    ):
        self.content = content
        self.tool_call_id = tool_call_id

class DenialMessage:
    def __init__(
            self,
            content: str
    ):
        self.content = content
        
class TuxAIState:
    def __init__(self):
        self.messages = []
        self.turns = 0

    def add_message(self, message):
        self.messages.append(message)
        if isinstance(message, HumanMessage):
            self.turns += 1
        if self.turns > 20:
            system_prompt = None
            if self.messages and isinstance(self.messages[0], SystemMessage):
                system_prompt = self.messages[0]

            i = 1 if not system_prompt else 2
            while i < len(self.messages) and not isinstance(self.messages[i], HumanMessage):
                i += 1
            self.messages = ([system_prompt] if system_prompt else []) + self.messages[i:]
            self.turns -= 1

    def is_last_state_confirmation(self) -> bool:
        if not self.messages:
            return False
        return isinstance(self.messages[-1], ConfirmationMessage)

    def __str__(self) -> str:
        return "\n".join(
            f"{message.__class__.__name__}: {repr(message.content.replace('\n', ' ').replace('  ', ' '))[:100]} ...; "
            f"Tools: {message.tool_calls if isinstance(message, AIMessage) else []}"
            for message in self.messages
        )

    def __repr__(self) -> str:
        return "\n".join(
            f"{message.__class__.__name__}: {repr(message.content.replace('\n', ' ').replace('  ', ' '))[:100]} ...; "
            f"Tools: {message.tool_calls if isinstance(message, AIMessage) else []}"
            for message in self.messages
        )


class TuxAIStateMachineNode:
    def __init__(self, name: str, handler=None):
        self.name = name
        self.handler = handler

    def __eq__(self, other_node) -> bool:
        if not isinstance(other_node, TuxAIStateMachineNode):
            return False
        return self.name == other_node.name

    def __str__(self) -> str:
        return f"TuxAIStateMachineNode({self.name})"

    def __repr__(self) -> str:
        return f"TuxAIStateMachineNode({self.name})"

END = TuxAIStateMachineNode('END', handler=lambda state: state)


class TuxAIStateMachine:
    def __init__(self):
        self.start_node = None
        self.nodes: Dict[str, TuxAIStateMachineNode] = {}
    
    def get_node(self, name: str) -> TuxAIStateMachineNode:
        if name not in self.nodes:
            raise ValueError(f"Node with name {name} does not exist.")
        return self.nodes[name]

    def add_node(self, name: str, handler) -> TuxAIStateMachineNode:
        if name in self.nodes:
            raise ValueError(f"Node with name {name} already exists.")
        self.nodes[name] = TuxAIStateMachineNode(name, handler)
        return self.nodes[name]

    def set_start_node(self, node: TuxAIStateMachineNode):
        self.start_node = node

    def run(self, init_state: TuxAIState, start_node: TuxAIStateMachineNode = None) -> TuxAIState:
        state: TuxAIState = init_state

        nodes_to_execute: List[TuxAIStateMachineNode] = [start_node or self.start_node]
        while len(nodes_to_execute) > 0:
            current_node: TuxAIStateMachineNode = nodes_to_execute.pop()
            if current_node == END:
                break

            # type: Tuple[TuxAIState, List[TuxAIStateMachineNode]]
            (state, next_nodes) = current_node.handler(state)
            if state.is_last_state_confirmation():
                logger.info("TuxAIStateMachine: Stopping execution at human confirmation node.")
                return state
            logger.info(f"TuxAIStateMachine: Transitioning from '{current_node.name}' -> {[f'{node.name}' for node in next_nodes]}")
            nodes_to_execute.extend(next_nodes)

        return state
from typing import List, Tuple
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from langchain_core.tools import BaseTool

from tuxos.storage.log import logger

from tuxos.storage.config import Settings
from tuxos.cpu.ai.state_machine import TuxAIState, TuxAIStateMachine, END, TuxAIStateMachineNode
from tuxos.cpu.ai.state_machine import ConfirmationMessage, DenialMessage
from tools.example import ExampleWeatherTools
from tools.todo import TodoTools
from tools.notion_tasks import NotionTasksTools

class TuxAIChatAgent:

    LLM = 'llm'
    TOOL_ORCHESTRATOR = 'tool_orchestrator'
    TOOL = 'tool'
    HUMAN_CONFIRMATION = 'human_confirmation'

    def __init__(self):
        logger.info("Initializing TuxAIChatAgent...")
        self.system_prompt = '''You are Tux, an AI assistant that helps with various tasks only for Manoj! 
            Look at your tools for what you can do.

            You are laconic and to the point in your responses. 
            You are messaging in a direct messaging interface (Slack). Your slang and tone should be casual and friendly.
        '''

        logger.info("Initializing AI state ...")
        self.state = TuxAIState()

        self.tools = ExampleWeatherTools.get_tools() + TodoTools.get_tools() + NotionTasksTools.get_tools()
        self.tools_map = {tool.name: tool for tool in self.tools}

        full_system_prompt = '\n\n'.join([
            self.system_prompt,
            ExampleWeatherTools.get_system_prompt(),
            TodoTools.get_system_prompt(),
            NotionTasksTools.get_system_prompt()
        ]).replace('\n\n\n\n', '\n\n').strip()

        self.state.add_message(SystemMessage(content=full_system_prompt))
        self.model = ChatOllama(model=Settings.get('ai/model'), host=Settings.get('ai/host')).bind_tools(self.tools)

        self.state_machine = TuxAIStateMachine()

        llm = self.state_machine.add_node(TuxAIChatAgent.LLM, self.handle_llm)
        self.state_machine.add_node(TuxAIChatAgent.TOOL_ORCHESTRATOR, self.handle_tool_orchestrator)
        self.state_machine.add_node(TuxAIChatAgent.TOOL, self.handle_tool)
        self.state_machine.add_node(TuxAIChatAgent.HUMAN_CONFIRMATION, self.handle_human_confirmation)

        self.state_machine.set_start_node(llm)

        logger.info("TuxAIChatAgent initialized successfully.")

    @staticmethod
    def __get_last_ai_message(state: TuxAIState):
        i = 0
        while i < len(state.messages) and isinstance(state.messages[-i - 1], ToolMessage):
            i += 1
        last_ai_message = state.messages[-i - 1] if i < len(state.messages) else None
        if not last_ai_message:
            logger.error(f"ERROR: No AI message found: ")
            logger.error(f"\n\n{state}\n\n")
            raise Exception("No AI message found!!!")
        if not isinstance(last_ai_message, AIMessage):
            logger.error(f"ERROR: Last message is not AIMessage: {last_ai_message}")
            logger.error(f"\n\n{state}\n\n")
            raise Exception("Last message is not AIMessage!!!")
        return last_ai_message, i

    def handle_llm(self, state: TuxAIState) -> Tuple[TuxAIState, List[TuxAIStateMachineNode]]:
        logger.info("Handling LLM...")
        # Changing state
        response = self.model.invoke(state.messages)
        state.add_message(response)

        # Deciding next nodes
        next_nodes = []
        last_message = state.messages[-1]
        if len(last_message.tool_calls) > 0:
            logger.info("There are tools to execute ...")
            next_nodes = [self.state_machine.get_node(TuxAIChatAgent.TOOL_ORCHESTRATOR)]
        else:
            logger.info("No tools to execute. Ending!")
            next_nodes = [END]

        return (state, next_nodes)

    def handle_tool_orchestrator(self, state: TuxAIState) -> Tuple[TuxAIState, List[TuxAIStateMachineNode]]:
        logger.info("Handling Tool Orchestrator...")

        # Deciding next nodes
        last_ai_message, n_tools_executed = TuxAIChatAgent.__get_last_ai_message(state)

        if len(last_ai_message.tool_calls) == 0:
            logger.error("ERROR: No tool calls found, how did it even come here! Ending!")
            logger.error(f'\n\n{state}\n\n')
            raise Exception("State machine drove into an invalid state!!!")

        if len(last_ai_message.tool_calls) - n_tools_executed < 0:
            logger.error("ERROR: More tools executed than tool calls. Ending!")
            logger.error(f'\n\n{state}\n\n')
            raise Exception("State machine drove into an invalid state!!!")

        if len(last_ai_message.tool_calls) - n_tools_executed == 0:
            logger.info("No more tools to execute ...")
            return (state, [self.state_machine.get_node(TuxAIChatAgent.LLM)])
        
        logger.info("There are more tools to execute ...")
        tool_call = last_ai_message.tool_calls[n_tools_executed]
        logger.info(f'Evaluating whether tool call {tool_call["name"]} needs human confirmation ...')
        if 'confirmed_by_human' in tool_call['args']:
            logger.info(f'Tool call {tool_call["name"]} requires human confirmation ...')
            tool: BaseTool = self.tools_map.get(tool_call["name"])
            tool_call['args']['confirmed_by_human'] = False
            confirmation_message = ConfirmationMessage(
                content=tool.invoke(tool_call['args']),
                tool_call_id=tool_call['id']
            )
            self.state.add_message(confirmation_message)
            return (state, [self.state_machine.get_node(TuxAIChatAgent.HUMAN_CONFIRMATION)])
        return (state, [self.state_machine.get_node(TuxAIChatAgent.TOOL)])

    def handle_tool(self, state: TuxAIState) -> Tuple[TuxAIState, List[TuxAIStateMachineNode]]:
        logger.info("Handling Tool ...")
        last_ai_message, n_tools_executed = TuxAIChatAgent.__get_last_ai_message(state)

        tool_call = last_ai_message.tool_calls[n_tools_executed]
        tool: BaseTool = self.tools_map.get(tool_call["name"])
        if not tool:
            error_msg = f"Tool '{tool_call['name']}' not found! Skipping tool execution."
            logger.error(error_msg)
            self.state.add_message(ToolMessage(content=error_msg, tool_call_id=tool_call['id']))
            return (state, [self.state_machine.get_node(TuxAIChatAgent.TOOL_ORCHESTRATOR)])

        logger.info(f"Invoking tool {tool_call['name']} with args {tool_call['args']} ...")
        tool_response = tool.invoke(tool_call['args'])
        logger.info(f"Tool response: {tool_response}")
        state.add_message(ToolMessage(content=tool_response, tool_call_id=tool_call['id']))

        return (state, [self.state_machine.get_node(TuxAIChatAgent.TOOL_ORCHESTRATOR)])

    def handle_human_confirmation(self, state: TuxAIState) -> Tuple[TuxAIState, List[TuxAIStateMachineNode]]:
        logger.info("Handling Human Confirmation ...")

        # Validating state
        if not isinstance(state.messages[-2], ConfirmationMessage) or not isinstance(state.messages[-1], HumanMessage):
            logger.error("ERROR: Last message is not Human and ConfirmationMessage. Ending!")
            logger.error(f'\n\n{state}\n\n')
            raise Exception("State machine drove into an invalid state!!!")
        human_message: HumanMessage = state.messages.pop()
        state.messages.pop()  # Remove the ConfirmationMessage as well

        # Confirmation message response processing
        if human_message.content.lower() not in ['yes', 'y', 'confirm', 'sure', 'go ahead', 'do it', 'please do', 'execute',
                                          'run', 'absolutely', 'affirmative']:
            logger.info("User did not confirm action.")
            
            # Remove all messages after the last HumanMessage, including the last HumanMessage
            i = 0
            while i < len(state.messages) and not isinstance(state.messages[-i - 1], HumanMessage):
                i += 1
            state.messages = state.messages[:-i-1] if i < len(state.messages) else []
            
            denial_message = "Okay! I won't proceed with that action."
            state.add_message(DenialMessage(content=denial_message))
            return (state, [END])
        
        logger.info("User confirmed action.")
        last_ai_message, n_tools_executed = TuxAIChatAgent.__get_last_ai_message(state)
        tool_call = last_ai_message.tool_calls[n_tools_executed]
        tool_call['args']['confirmed_by_human'] = True
        return (state, [self.state_machine.get_node(TuxAIChatAgent.TOOL)])

    def get_response(self, user_input: str) -> str:
        logger.info(f"User Input: {user_input}")
        if self.state.is_last_state_confirmation():
            self.state.add_message(HumanMessage(content=user_input))
            self.state = self.state_machine.run(self.state, start_node=self.state_machine.get_node(TuxAIChatAgent.HUMAN_CONFIRMATION))
        else:
            self.state.add_message(HumanMessage(content=user_input))
            self.state = self.state_machine.run(self.state)

        response = self.state.messages[-1]
        if isinstance(response, AIMessage):
            response = response.content.split('</think>')[-1].strip()
            return response or "~~ Quiet ~~"
        if isinstance(response, DenialMessage):
            denial_message = self.state.messages.pop()
            return denial_message.content

        elif isinstance(response, ConfirmationMessage):
            return response.content
        else:
            logger.error(f"Last message is neither AIMessage nor ConfirmationMessage: {response}")
            logger.error(f"\n\n{self.state}\n\n")
            raise Exception("State machine drove into an invalid state!!!")
    
    def reset_state(self):
        self.state = TuxAIState()
        full_system_prompt = '\n\n'.join([
            self.system_prompt,
            ExampleWeatherTools.get_system_prompt(),
            TodoTools.get_system_prompt(),
            NotionTasksTools.get_system_prompt()
        ]).replace('\n\n\n\n', '\n\n').strip()

        self.state.add_message(SystemMessage(content=full_system_prompt))
        logger.info("State has been reset.")

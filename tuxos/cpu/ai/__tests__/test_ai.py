import unittest
import os
from unittest.mock import patch
import sys
import importlib
from pathlib import Path

# Add the project root to sys.path to import tuxos modules
project_root = Path(__file__).parent.parent.parent.parent.parent
print(project_root)
sys.path.insert(0, str(project_root))

# Set DATA_DIR to point to var directory in project root
DATA_DIR = os.path.join(project_root, "var")
os.environ['DATA_DIR'] = DATA_DIR

print(f"DATA_DIR set to: {os.environ.get('DATA_DIR')}")

from tuxos.cpu.ai.state_machine import TuxAIState, TuxAIStateMachineNode, TuxAIStateMachine, END
from tuxos.cpu.ai.state_machine import HumanMessage, AIMessage, SystemMessage, ConfirmationMessage


class TestStateMachineModule(unittest.TestCase):
    def test_tux_ai_state_messages(self):
        self.state = TuxAIState()
        for _ in range(10):
            self.state.add_message(HumanMessage("Hello"))
        self.assertEqual(self.state.turns, 10)
        
    def test_tux_ai_state_turns_limit(self):
        self.state = TuxAIState()
        for _ in range(23):
            self.state.add_message(HumanMessage("Hello"))
        self.assertEqual(self.state.turns, 20)
        self.assertEqual(len(self.state.messages), 20)
    
    def test_tux_ai_state_confirmation(self):
        self.state = TuxAIState()
        self.state.add_message(HumanMessage("Hello"))
        self.assertFalse(self.state.is_last_state_confirmation())
        self.state.add_message(ConfirmationMessage("Are you sure?", tool_call_id="123"))
        self.assertTrue(self.state.is_last_state_confirmation())
    
    def test_tux_ai_state_str_repr(self):
        self.state = TuxAIState()
        self.state.add_message(SystemMessage("System initialized"))
        self.state.add_message(HumanMessage("Hello"))
        self.state.add_message(AIMessage("Hi there!", tool_calls=[]))
        state_str = str(self.state)
        state_repr = repr(self.state)
        self.assertIn("SystemMessage", state_str)
        self.assertIn("HumanMessage", state_str)
        self.assertIn("AIMessage", state_str)
        self.assertEqual(state_str, state_repr)

    def test_tux_ai_state_machine_node(self):
        node1 = TuxAIStateMachineNode("node1")
        node2 = TuxAIStateMachineNode("node1")
        node3 = TuxAIStateMachineNode("node2")
        self.assertEqual(node1, node2)
        self.assertNotEqual(node1, node3)

    def test_tux_ai_state_machine_raw_run(self):
        machine = TuxAIStateMachine()
        
        n1 = machine.add_node('node1', lambda state: state.add_message(AIMessage("Transitioning to node2")) or (state, [n2]))
        n2 = machine.add_node('node2', lambda state: state.add_message(AIMessage("Transitioning to End")) or (state, [END]))
        machine.set_start_node(n1)

        self.assertEqual(machine.start_node, n1)
        self.assertEqual(machine.get_node('node1'), n1)
        self.assertEqual(machine.get_node('node2'), n2)
        self.assertRaises(Exception, machine.get_node, 'nonexistent')

        state = TuxAIState()
        self.assertEqual(len(state.messages), 0)
        state = machine.run(state)

        self.assertEqual(len(state.messages), 2)
        self.assertIn("Transitioning to node2", state.messages[0].content)
        self.assertIn("Transitioning to End", state.messages[1].content)

    def test_tux_ai_state_machine_run_with_node(self):
        machine = TuxAIStateMachine()
        
        n1 = machine.add_node('node1', lambda state: state.add_message(AIMessage("Transitioning to node2")) or (state, [n2]))
        n2 = machine.add_node('node2', lambda state: state.add_message(AIMessage("Transitioning to End")) or (state, [END]))
        machine.set_start_node(n1)

        state = TuxAIState()
        self.assertEqual(len(state.messages), 0)
        state = machine.run(state, n2)

        self.assertEqual(len(state.messages), 1)
        self.assertIn("Transitioning to End", state.messages[0].content)
    
    def test_tux_ai_state_machine_confirmation_msg(self):
        machine = TuxAIStateMachine()
        
        n1 = machine.add_node('node1', lambda state: state.add_message(AIMessage("Transitioning to node2")) or (state, [n2]))
        n2 = machine.add_node('node2', lambda state: state.add_message(ConfirmationMessage("Are you sure?", tool_call_id="123")) or (state, [n3]))
        n3 = machine.add_node('node3', lambda state: state.add_message(AIMessage("This should not be reached")) or (state, [END]))
        machine.set_start_node(n1)

        state = TuxAIState()
        self.assertEqual(len(state.messages), 0)
        state = machine.run(state)

        self.assertEqual(len(state.messages), 2)
        self.assertIn("Transitioning to node2", state.messages[0].content)
        self.assertIn("Are you sure?", state.messages[1].content)
        self.assertTrue(state.is_last_state_confirmation())

        state = TuxAIState()
        self.assertEqual(len(state.messages), 0)
        state = machine.run(state)

        self.assertEqual(len(state.messages), 2)
        self.assertIn("Transitioning to node2", state.messages[0].content)
        self.assertIn("Are you sure?", state.messages[1].content)
        self.assertTrue(state.is_last_state_confirmation())

if __name__ == '__main__':
    unittest.main()

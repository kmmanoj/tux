from time import time
import unittest
import os
from unittest.mock import patch
import sys
import importlib
from pathlib import Path

# Add the project root to sys.path to import tuxos modules
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

# Set DATA_DIR to point to var directory in project root
DATA_DIR = os.path.join(project_root, "var")
os.environ['DATA_DIR'] = DATA_DIR

print(f"DATA_DIR set to: {os.environ.get('DATA_DIR')}")


class TestHealthModule(unittest.TestCase):
    
    def setUp(self):
        """Set up test environment before each test"""
        # Ensure DATA_DIR environment variable is set
        os.environ['DATA_DIR'] = DATA_DIR
        
        # Import and reload the config module to pick up the new DATA_DIR
        from tuxos.storage import health
        importlib.reload(health)
        
        # Import the classes we need for testing
        from tuxos.storage.health import Health
        self.Health = Health

        # Verify config directory exists
        self.config_dir = os.path.join(DATA_DIR, 'config')
        self.assertTrue(os.path.exists(self.config_dir), 
                       f"Config directory {self.config_dir} should exist")

    def test_get_next_check(self):
        """Test the get_next_check method"""
        next_check = self.Health.get_next_check()
        self.assertIsInstance(next_check, float, "next_check should be a float")
        self.assertGreaterEqual(next_check, 0, "next_check should be a positive float")
    
    def test_ack_healthy(self):
        """Test the ack_healthy method"""
        # Call ack_healthy to update the health.json file
        self.Health.ack_healthy()
        
        # Verify that next_check has been updated
        next_check = self.Health.get_next_check()
        self.assertIsInstance(next_check, float, "next_check should be a float")
        self.assertGreater(next_check, time(), "next_check should be in the future")
        
        self.Health.reset()

if __name__ == '__main__':
    unittest.main()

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


class TestConfigModule(unittest.TestCase):
    
    def setUp(self):
        """Set up test environment before each test"""
        # Ensure DATA_DIR environment variable is set
        os.environ['DATA_DIR'] = DATA_DIR
        
        # Import and reload the config module to pick up the new DATA_DIR
        from tuxos.storage import config
        importlib.reload(config)
        
        # Import the classes we need for testing
        from tuxos.storage.config import Settings, Feature, Secret
        self.Settings = Settings
        self.Feature = Feature
        self.Secret = Secret

        # Verify config directory exists
        self.config_dir = os.path.join(DATA_DIR, 'config')
        self.assertTrue(os.path.exists(self.config_dir), 
                       f"Config directory {self.config_dir} should exist")

    def test_settings_get_simple_key(self):
        """Test getting a simple setting value"""
        result = self.Settings.get("test/simple")
        self.assertEqual(result, "simple")

    def test_settings_get_nested_object(self):
        """Test getting a nested object from settings"""
        result = self.Settings.get("test/nested")
        expected = {
            "inner": "inner"
        }
        self.assertEqual(result, expected)

    def test_settings_get_array_element(self):
        """Test getting array elements from settings"""
        test_list = self.Settings.get("test/list")
        self.assertIsInstance(test_list, list)
        self.assertEqual(len(test_list), 2)
        
        # Test first server
        first_instance = test_list[0]
        self.assertEqual(first_instance["id"], 0)
        self.assertEqual(first_instance["name"], "zero")

    def test_feature_evaluate_boolean_values(self):
        """Test evaluating feature flags"""
        # Test boolean feature flag
        result = self.Feature.evaluate("test/enabled")
        self.assertTrue(result)
        
        # Test nested boolean feature flag  
        result = self.Feature.evaluate("test/nested/disabled")
        self.assertFalse(result)
    
    def test_feature_list_all(self):
        """Test listing all feature flags"""
        all_features = self.Feature.list_all()
        
        self.assertIn(("test/enabled", True), list(all_features.items()))
        self.assertIn(("test/nested/disabled", False), list(all_features.items()))
    
    def test_feature_set_feature_flag(self):
        """Test setting a feature flag"""
        self.Feature.set("test/enabled", False)
        result = self.Feature.evaluate("test/enabled")
        self.assertFalse(result)
        
        # Reset to original value for other tests
        self.Feature.set("test/enabled", True)

    def test_feature_set_invalid_key_raises_exception(self):
        """Test that setting an invalid feature flag raises exception"""
        key = "test/non_existent/enabled"
        with self.assertRaises(Exception) as context:
            self.Feature.set(key, False)
        self.assertEqual(f"Feature {key} not found!", str(context.exception))

    def test_secret_get_simple_key(self):
        """Test getting a simple secret value"""
        result = self.Secret.get("test/key")
        self.assertEqual(result, "supersecret")

    def test_nonexistent_key_raises_exception(self):
        """Test that accessing nonexistent keys raises exceptions"""
        with self.assertRaises(Exception) as context:
            self.Secret.get("nonexistent/key")
        self.assertIn("not found", str(context.exception))

        with self.assertRaises(Exception) as context:
            self.Settings.get("nonexistent/key")
        self.assertIn("not found", str(context.exception))
        
        with self.assertRaises(Exception) as context:
            self.Feature.evaluate("nonexistent/feature")
        self.assertIn("not found", str(context.exception))

    def test_deep_nested_key_path(self):
        """Test accessing deeply nested key paths"""
        # Test multiple levels of nesting
        result = self.Settings.get("test/list/0/name")
        self.assertEqual(result, "zero")

    @patch.dict(os.environ, {'DATA_DIR': '/nonexistent/path'})
    def test_missing_config_dir_raises_exception(self):
        """Test that missing config directory raises exception on import"""
        # We need to reload the module to test the initialization
        with self.assertRaises(Exception) as context:
            # Import the module with invalid DATA_DIR
            import importlib
            from tuxos.storage import config
            importlib.reload(config)
        self.assertIn("Config root dir not found", str(context.exception))

    @patch.dict(os.environ, {}, clear=True)
    def test_missing_data_env_raises_exception(self):
        """Test that missing DATA environment variable raises exception"""
        with self.assertRaises(Exception) as context:
            # Import the module without DATA env var
            import importlib
            from tuxos.storage import config
            importlib.reload(config)
        self.assertIn("DATA_DIR env not set", str(context.exception))

if __name__ == '__main__':
    unittest.main()

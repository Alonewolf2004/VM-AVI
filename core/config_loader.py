import yaml
import os
from typing import Dict, Any, Optional

class ConfigLoader:
    _instance = None
    _settings = None
    _testcases = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._settings is None:
            self._load_configs()

    def _load_configs(self):
        config_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config')
        
        with open(os.path.join(config_dir, 'settings.yaml'), 'r') as f:
            self._settings = yaml.safe_load(f)
        
        with open(os.path.join(config_dir, 'testcases.yaml'), 'r') as f:
            self._testcases = yaml.safe_load(f)

    @property
    def settings(self) -> Dict[str, Any]:
        return self._settings

    @property
    def testcases(self) -> Dict[str, Any]:
        return self._testcases

    def get_api_config(self) -> Dict[str, Any]:
        return self._settings.get('api', {})

    def get_credentials(self) -> Dict[str, str]:
        return self._settings.get('credentials', {})

    def get_test_suites(self) -> list:
        return self._testcases.get('test_suites', [])

    def get_mock_config(self) -> Dict[str, Any]:
        return self._testcases.get('mock_components', {})

    def get_execution_config(self) -> Dict[str, Any]:
        return self._settings.get('execution', {})

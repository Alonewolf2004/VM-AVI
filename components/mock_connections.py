from typing import Dict, Any, Optional
from core.logger import Logger

class MockSSH:
    def __init__(self, host: str, port: int = 22, username: str = "admin"):
        self.host = host
        self.port = port
        self.username = username
        self.logger = Logger.get_logger("MockSSH")

    def connect(self) -> bool:
        self.logger.info(f"MOCK_SSH: Connecting to {self.host}:{self.port} as {self.username}...")
        self.logger.info("MOCK_SSH: Connection established successfully")
        return True

    def execute_command(self, command: str) -> Dict[str, Any]:
        self.logger.info(f"MOCK_SSH: Executing command: {command}")
        return {
            "stdout": f"Mock output for: {command}",
            "stderr": "",
            "exit_code": 0
        }

    def disconnect(self):
        self.logger.info(f"MOCK_SSH: Disconnecting from {self.host}")


class MockRDP:
    def __init__(self, host: str, port: int = 3389, username: str = "administrator"):
        self.host = host
        self.port = port
        self.username = username
        self.logger = Logger.get_logger("MockRDP")

    def connect(self) -> bool:
        self.logger.info(f"MOCK_RDP: Validating remote connection to {self.host}:{self.port}...")
        self.logger.info("MOCK_RDP: Remote desktop session established")
        return True

    def take_screenshot(self) -> str:
        self.logger.info("MOCK_RDP: Capturing screenshot...")
        return "/mock/path/screenshot.png"

    def run_powershell(self, script: str) -> Dict[str, Any]:
        self.logger.info(f"MOCK_RDP: Running PowerShell script: {script[:50]}...")
        return {
            "output": f"Mock PowerShell output for: {script}",
            "exit_code": 0
        }

    def disconnect(self):
        self.logger.info(f"MOCK_RDP: Closing session to {self.host}")

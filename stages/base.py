from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class TestStatus(Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    PASSED = "PASSED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"

@dataclass
class StageResult:
    stage_name: str
    status: TestStatus
    message: str
    data: Optional[Dict[str, Any]] = None

@dataclass
class TestResult:
    test_id: str
    test_name: str
    status: TestStatus
    stages: list
    duration: float = 0.0
    error_message: str = ""


class BaseStage(ABC):
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> StageResult:
        pass


class BaseTestCase(ABC):
    def __init__(self, test_id: str, test_name: str, config: Dict[str, Any]):
        self.test_id = test_id
        self.test_name = test_name
        self.config = config
        self.stages = []
        self.context = {}

    def add_stage(self, stage: BaseStage):
        self.stages.append(stage)

    @abstractmethod
    def setup(self):
        pass

    @abstractmethod
    def teardown(self):
        pass

    def run(self) -> TestResult:
        stage_results = []
        overall_status = TestStatus.PASSED
        
        for stage in self.stages:
            result = stage.execute(self.context)
            stage_results.append(result)
            
            if result.status == TestStatus.FAILED:
                overall_status = TestStatus.FAILED
                break
        
        return TestResult(
            test_id=self.test_id,
            test_name=self.test_name,
            status=overall_status,
            stages=stage_results
        )

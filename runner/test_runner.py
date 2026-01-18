import time
from typing import Dict, Any, List
from concurrent.futures import ThreadPoolExecutor, as_completed

from core.config_loader import ConfigLoader
from core.api_client import APIClient
from core.logger import Logger
from components.lb_api import LoadBalancerAPI
from components.mock_connections import MockSSH, MockRDP
from stages import (
    PreFetcherStage,
    PreValidationStage,
    TaskTriggerStage,
    PostValidationStage,
    TestStatus,
    TestResult,
    StageResult
)


class TestRunner:
    def __init__(self):
        self.config = ConfigLoader()
        self.logger = Logger.get_logger("TestRunner", self.config.get_execution_config().get("log_level", "INFO"))
        self.api_client = None
        self.lb_api = None
        self.results = []

    def initialize(self) -> bool:
        api_config = self.config.get_api_config()
        creds = self.config.get_credentials()
        
        self.api_client = APIClient(
            base_url=api_config.get("base_url"),
            timeout=api_config.get("timeout", 30),
            retry_attempts=api_config.get("retry_attempts", 3)
        )

        self.logger.info("Registering user...")
        reg_result = self.api_client.register(creds["username"], creds["password"])
        self.logger.info(f"Registration response: {reg_result.get('status_code')}")

        self.logger.info("Logging in...")
        if not self.api_client.login(creds["username"], creds["password"]):
            self.logger.error("Login failed")
            return False
        
        self.logger.info("Login successful, token acquired")
        self.lb_api = LoadBalancerAPI(self.api_client)
        
        return True

    def run_mock_components(self):
        mock_config = self.config.get_mock_config()
        
        if mock_config.get("ssh"):
            ssh_config = mock_config["ssh"]
            ssh = MockSSH(
                host=ssh_config.get("host"),
                port=ssh_config.get("port", 22),
                username=ssh_config.get("username", "admin")
            )
            ssh.connect()
            ssh.execute_command("show system status")
            ssh.disconnect()

        if mock_config.get("rdp"):
            rdp_config = mock_config["rdp"]
            rdp = MockRDP(
                host=rdp_config.get("host"),
                port=rdp_config.get("port", 3389),
                username=rdp_config.get("username", "administrator")
            )
            rdp.connect()
            rdp.run_powershell("Get-Service")
            rdp.disconnect()

    def build_stages(self, test_case: Dict[str, Any]) -> List:
        stages = []
        stage_config = test_case.get("stages", {})
        target_vs = test_case.get("target_vs_name")

        if stage_config.get("pre_fetch", {}).get("enabled"):
            entities = stage_config["pre_fetch"].get("fetch_entities", [])
            stages.append(PreFetcherStage(self.lb_api, entities))

        if stage_config.get("pre_validation", {}).get("enabled"):
            expected = stage_config["pre_validation"].get("expected_state", {})
            stages.append(PreValidationStage(self.lb_api, target_vs, expected))

        if stage_config.get("task", {}).get("enabled"):
            action = stage_config["task"].get("action", "disable")
            payload = stage_config["task"].get("payload", {"enabled": False})
            stages.append(TaskTriggerStage(self.lb_api, action, payload))

        if stage_config.get("post_validation", {}).get("enabled"):
            expected = stage_config["post_validation"].get("expected_state", {})
            stages.append(PostValidationStage(self.lb_api, expected))

        return stages

    def execute_test(self, test_case: Dict[str, Any]) -> TestResult:
        test_id = test_case.get("id")
        test_name = test_case.get("name")
        
        self.logger.info(f"\n{'#'*60}")
        self.logger.info(f"EXECUTING: [{test_id}] {test_name}")
        self.logger.info(f"{'#'*60}")
        
        start_time = time.time()
        context = {}
        stage_results = []
        overall_status = TestStatus.PASSED
        error_msg = ""

        stages = self.build_stages(test_case)

        for stage in stages:
            result = stage.execute(context)
            stage_results.append(result)
            
            if result.status == TestStatus.FAILED:
                overall_status = TestStatus.FAILED
                error_msg = result.message
                self.logger.error(f"Stage {stage.name} failed: {result.message}")
                break

        duration = time.time() - start_time
        
        return TestResult(
            test_id=test_id,
            test_name=test_name,
            status=overall_status,
            stages=stage_results,
            duration=duration,
            error_message=error_msg
        )

    def run_parallel(self, test_cases: List[Dict[str, Any]]) -> List[TestResult]:
        workers = self.config.get_execution_config().get("parallel_workers", 4)
        results = []
        
        self.logger.info(f"\nRunning {len(test_cases)} tests in parallel with {workers} workers")
        
        with ThreadPoolExecutor(max_workers=workers) as executor:
            future_to_test = {
                executor.submit(self.execute_test, tc): tc 
                for tc in test_cases
            }
            
            for future in as_completed(future_to_test):
                test_case = future_to_test[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    self.logger.error(f"Test {test_case.get('id')} raised exception: {e}")
                    results.append(TestResult(
                        test_id=test_case.get("id"),
                        test_name=test_case.get("name"),
                        status=TestStatus.FAILED,
                        stages=[],
                        error_message=str(e)
                    ))
        
        return results

    def run_sequential(self, test_cases: List[Dict[str, Any]]) -> List[TestResult]:
        results = []
        for tc in test_cases:
            result = self.execute_test(tc)
            results.append(result)
        return results

    def print_summary(self, results: List[TestResult]):
        self.logger.info("\n" + "="*60)
        self.logger.info("TEST EXECUTION SUMMARY")
        self.logger.info("="*60)
        
        passed = sum(1 for r in results if r.status == TestStatus.PASSED)
        failed = sum(1 for r in results if r.status == TestStatus.FAILED)
        
        for r in results:
            status_icon = "✓" if r.status == TestStatus.PASSED else "✗"
            self.logger.info(f"  [{status_icon}] {r.test_id}: {r.test_name} - {r.status.value} ({r.duration:.2f}s)")
            if r.error_message:
                self.logger.info(f"      Error: {r.error_message}")
        
        self.logger.info("-"*60)
        self.logger.info(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
        self.logger.info("="*60)

    def run(self, parallel: bool = True):
        self.logger.info("="*60)
        self.logger.info("AVI LOAD BALANCER TEST AUTOMATION FRAMEWORK")
        self.logger.info("="*60)

        if not self.initialize():
            self.logger.error("Initialization failed, aborting")
            return

        self.logger.info("\nRunning mock component checks...")
        self.run_mock_components()

        test_suites = self.config.get_test_suites()
        
        for suite in test_suites:
            self.logger.info(f"\nExecuting Suite: {suite.get('name')}")
            self.logger.info(f"Description: {suite.get('description')}")
            
            test_cases = suite.get("test_cases", [])
            
            if parallel and len(test_cases) > 1:
                results = self.run_parallel(test_cases)
            else:
                results = self.run_sequential(test_cases)
            
            self.results.extend(results)

        self.print_summary(self.results)

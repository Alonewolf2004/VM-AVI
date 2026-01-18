from typing import Dict, Any
from stages.base import BaseStage, StageResult, TestStatus
from components.lb_api import LoadBalancerAPI
from core.logger import Logger, log_stage

class PreValidationStage(BaseStage):
    def __init__(self, lb_api: LoadBalancerAPI, target_vs_name: str, expected_state: Dict[str, Any]):
        super().__init__("PreValidation")
        self.lb_api = lb_api
        self.target_vs_name = target_vs_name
        self.expected_state = expected_state
        self.logger = Logger.get_logger("PreValidation")

    @log_stage("PRE-VALIDATION")
    def execute(self, context: Dict[str, Any]) -> StageResult:
        try:
            self.logger.info(f"Looking for Virtual Service: {self.target_vs_name}")
            
            vs = self.lb_api.find_virtualservice_by_name(self.target_vs_name)
            
            if not vs:
                self.logger.error(f"Virtual Service '{self.target_vs_name}' not found")
                return StageResult(
                    stage_name=self.name,
                    status=TestStatus.FAILED,
                    message=f"VS '{self.target_vs_name}' not found"
                )

            vs_uuid = vs.get("uuid")
            context["target_vs_uuid"] = vs_uuid
            context["target_vs"] = vs
            
            self.logger.info(f"Found VS with UUID: {vs_uuid}")

            for key, expected_value in self.expected_state.items():
                actual_value = vs.get(key)
                if actual_value != expected_value:
                    self.logger.error(f"Validation failed: {key} = {actual_value}, expected {expected_value}")
                    return StageResult(
                        stage_name=self.name,
                        status=TestStatus.FAILED,
                        message=f"Expected {key}={expected_value}, got {actual_value}"
                    )
                self.logger.info(f"Validated: {key} = {actual_value} ✓")

            return StageResult(
                stage_name=self.name,
                status=TestStatus.PASSED,
                message="Pre-validation passed",
                data={"uuid": vs_uuid, "vs": vs}
            )

        except Exception as e:
            self.logger.error(f"Pre-validation failed: {e}")
            return StageResult(
                stage_name=self.name,
                status=TestStatus.FAILED,
                message=str(e)
            )

from typing import Dict, Any
from stages.base import BaseStage, StageResult, TestStatus
from components.lb_api import LoadBalancerAPI
from core.logger import Logger, log_stage

class PostValidationStage(BaseStage):
    def __init__(self, lb_api: LoadBalancerAPI, expected_state: Dict[str, Any]):
        super().__init__("PostValidation")
        self.lb_api = lb_api
        self.expected_state = expected_state
        self.logger = Logger.get_logger("PostValidation")

    @log_stage("POST-VALIDATION")
    def execute(self, context: Dict[str, Any]) -> StageResult:
        try:
            vs_uuid = context.get("target_vs_uuid")
            
            if not vs_uuid:
                return StageResult(
                    stage_name=self.name,
                    status=TestStatus.FAILED,
                    message="No target VS UUID in context"
                )

            self.logger.info(f"Fetching VS {vs_uuid} for post-validation...")
            
            vs = self.lb_api.get_virtualservice_by_uuid(vs_uuid)
            
            if not vs:
                return StageResult(
                    stage_name=self.name,
                    status=TestStatus.FAILED,
                    message="Failed to fetch VS for validation"
                )

            for key, expected_value in self.expected_state.items():
                actual_value = vs.get(key)
                if actual_value != expected_value:
                    self.logger.error(f"Post-validation failed: {key} = {actual_value}, expected {expected_value}")
                    return StageResult(
                        stage_name=self.name,
                        status=TestStatus.FAILED,
                        message=f"Expected {key}={expected_value}, got {actual_value}"
                    )
                self.logger.info(f"Verified: {key} = {actual_value} ✓")

            self.logger.info("Post-validation passed - VS successfully disabled")
            
            return StageResult(
                stage_name=self.name,
                status=TestStatus.PASSED,
                message="Post-validation passed",
                data=vs
            )

        except Exception as e:
            self.logger.error(f"Post-validation failed: {e}")
            return StageResult(
                stage_name=self.name,
                status=TestStatus.FAILED,
                message=str(e)
            )

from typing import Dict, Any
from stages.base import BaseStage, StageResult, TestStatus
from components.lb_api import LoadBalancerAPI
from core.logger import Logger, log_stage

class TaskTriggerStage(BaseStage):
    def __init__(self, lb_api: LoadBalancerAPI, action: str, payload: Dict[str, Any]):
        super().__init__("TaskTrigger")
        self.lb_api = lb_api
        self.action = action
        self.payload = payload
        self.logger = Logger.get_logger("TaskTrigger")

    @log_stage("TASK/TRIGGER")
    def execute(self, context: Dict[str, Any]) -> StageResult:
        try:
            vs_uuid = context.get("target_vs_uuid")
            
            if not vs_uuid:
                return StageResult(
                    stage_name=self.name,
                    status=TestStatus.FAILED,
                    message="No target VS UUID in context"
                )

            self.logger.info(f"Executing {self.action} on VS: {vs_uuid}")
            self.logger.info(f"Payload: {self.payload}")

            response = self.lb_api.update_virtualservice(vs_uuid, self.payload)
            
            status_code = response.get("status_code", 0)
            
            if status_code == 200:
                data = response.get("data", {})
                self.logger.info(f"Update successful. Response enabled={data.get('enabled')}")
                context["task_response"] = data
                
                return StageResult(
                    stage_name=self.name,
                    status=TestStatus.PASSED,
                    message=f"Successfully executed {self.action}",
                    data=data
                )
            else:
                error = response.get("error", f"HTTP {status_code}")
                self.logger.error(f"Update failed: {error}")
                return StageResult(
                    stage_name=self.name,
                    status=TestStatus.FAILED,
                    message=f"API call failed: {error}"
                )

        except Exception as e:
            self.logger.error(f"Task execution failed: {e}")
            return StageResult(
                stage_name=self.name,
                status=TestStatus.FAILED,
                message=str(e)
            )

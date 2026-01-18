from typing import Dict, Any
from stages.base import BaseStage, StageResult, TestStatus
from components.lb_api import LoadBalancerAPI
from core.logger import Logger, log_stage

class PreFetcherStage(BaseStage):
    def __init__(self, lb_api: LoadBalancerAPI, entities: list):
        super().__init__("PreFetcher")
        self.lb_api = lb_api
        self.entities = entities
        self.logger = Logger.get_logger("PreFetcher")

    @log_stage("PRE-FETCHER")
    def execute(self, context: Dict[str, Any]) -> StageResult:
        fetched_data = {}
        
        try:
            if "tenants" in self.entities:
                tenants = self.lb_api.get_all_tenants()
                fetched_data["tenants"] = tenants
                self.logger.info(f"Fetched {len(tenants)} tenants")
                for t in tenants[:5]:
                    self.logger.info(f"  - Tenant: {t.get('name', 'Unknown')}")

            if "virtualservices" in self.entities:
                vs_list = self.lb_api.get_all_virtualservices()
                fetched_data["virtualservices"] = vs_list
                self.logger.info(f"Fetched {len(vs_list)} virtual services")
                for vs in vs_list[:5]:
                    self.logger.info(f"  - VS: {vs.get('name', 'Unknown')}")

            if "serviceengines" in self.entities:
                se_list = self.lb_api.get_all_serviceengines()
                fetched_data["serviceengines"] = se_list
                self.logger.info(f"Fetched {len(se_list)} service engines")
                for se in se_list[:5]:
                    self.logger.info(f"  - SE: {se.get('name', 'Unknown')}")

            context["fetched_data"] = fetched_data
            
            return StageResult(
                stage_name=self.name,
                status=TestStatus.PASSED,
                message="Pre-fetch completed successfully",
                data=fetched_data
            )
            
        except Exception as e:
            self.logger.error(f"Pre-fetch failed: {e}")
            return StageResult(
                stage_name=self.name,
                status=TestStatus.FAILED,
                message=str(e)
            )

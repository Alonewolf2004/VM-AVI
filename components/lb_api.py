from typing import Dict, Any, List, Optional
from core.api_client import APIClient
from core.logger import Logger

class LoadBalancerAPI:
    def __init__(self, client: APIClient):
        self.client = client
        self.logger = Logger.get_logger("LoadBalancerAPI")

    def get_all_tenants(self) -> List[Dict[str, Any]]:
        response = self.client.get("/api/tenant")
        if response.get("status_code") == 200:
            data = response.get("data", {})
            results = data.get("results", []) if isinstance(data, dict) else data
            return results if isinstance(results, list) else []
        return []

    def get_all_virtualservices(self) -> List[Dict[str, Any]]:
        response = self.client.get("/api/virtualservice")
        if response.get("status_code") == 200:
            data = response.get("data", {})
            results = data.get("results", []) if isinstance(data, dict) else data
            return results if isinstance(results, list) else []
        return []

    def get_all_serviceengines(self) -> List[Dict[str, Any]]:
        response = self.client.get("/api/serviceengine")
        if response.get("status_code") == 200:
            data = response.get("data", {})
            results = data.get("results", []) if isinstance(data, dict) else data
            return results if isinstance(results, list) else []
        return []

    def get_virtualservice_by_uuid(self, uuid: str) -> Optional[Dict[str, Any]]:
        response = self.client.get(f"/api/virtualservice/{uuid}")
        if response.get("status_code") == 200:
            return response.get("data")
        return None

    def update_virtualservice(self, uuid: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self.client.put(f"/api/virtualservice/{uuid}", payload)

    def find_virtualservice_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        all_vs = self.get_all_virtualservices()
        for vs in all_vs:
            if vs.get("name") == name:
                return vs
        return None

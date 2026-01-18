import requests
from requests.auth import HTTPBasicAuth
from typing import Dict, Any, Optional
import time

class APIClient:
    def __init__(self, base_url: str, timeout: int = 30, retry_attempts: int = 3):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.retry_attempts = retry_attempts
        self.token = None
        self.session = requests.Session()

    def register(self, username: str, password: str) -> Dict[str, Any]:
        url = f"{self.base_url}/register"
        payload = {"username": username, "password": password}
        
        response = self.session.post(url, json=payload, timeout=self.timeout)
        return {"status_code": response.status_code, "data": response.json() if response.text else {}}

    def login(self, username: str, password: str) -> bool:
        url = f"{self.base_url}/login"
        
        for attempt in range(self.retry_attempts):
            try:
                response = self.session.post(
                    url, 
                    auth=HTTPBasicAuth(username, password),
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    data = response.json()
                    self.token = data.get('token')
                    self.session.headers.update({
                        'Authorization': f'Bearer {self.token}'
                    })
                    return True
                    
            except requests.RequestException:
                if attempt < self.retry_attempts - 1:
                    time.sleep(2 ** attempt)
                    
        return False

    def get(self, endpoint: str) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        
        for attempt in range(self.retry_attempts):
            try:
                response = self.session.get(url, timeout=self.timeout)
                return {
                    "status_code": response.status_code,
                    "data": response.json() if response.text else {}
                }
            except requests.RequestException as e:
                if attempt < self.retry_attempts - 1:
                    time.sleep(2 ** attempt)
                else:
                    return {"status_code": 0, "error": str(e)}
        
        return {"status_code": 0, "error": "Max retries exceeded"}

    def put(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        
        for attempt in range(self.retry_attempts):
            try:
                response = self.session.put(url, json=payload, timeout=self.timeout)
                return {
                    "status_code": response.status_code,
                    "data": response.json() if response.text else {}
                }
            except requests.RequestException as e:
                if attempt < self.retry_attempts - 1:
                    time.sleep(2 ** attempt)
                else:
                    return {"status_code": 0, "error": str(e)}
        
        return {"status_code": 0, "error": "Max retries exceeded"}

    def post(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.post(url, json=payload, timeout=self.timeout)
            return {
                "status_code": response.status_code,
                "data": response.json() if response.text else {}
            }
        except requests.RequestException as e:
            return {"status_code": 0, "error": str(e)}

# AVI Load Balancer Test Automation Framework

A Python-based modular test automation framework for interacting with VMware AVI Load Balancer APIs.

## Project Structure

```
banao/
├── config/
│   ├── settings.yaml      # API endpoints, credentials, execution settings
│   └── testcases.yaml     # Test case definitions and mock component configs
├── core/
│   ├── api_client.py      # HTTP client with auth and retry logic
│   ├── config_loader.py   # YAML configuration parser
│   └── logger.py          # Centralized logging
├── components/
│   ├── lb_api.py          # Load Balancer API wrapper
│   └── mock_connections.py # Mock SSH/RDP implementations
├── stages/
│   ├── base.py            # Abstract base classes
│   ├── pre_fetcher.py     # Pre-Fetcher stage
│   ├── pre_validation.py  # Pre-Validation stage
│   ├── task_trigger.py    # Task/Trigger stage
│   └── post_validation.py # Post-Validation stage
├── runner/
│   └── test_runner.py     # Main test orchestrator
├── results/               # Test logs and outputs
├── main.py                # Entry point
├── requirements.txt       # Dependencies
└── README.md
```

## Setup

1. Install Python 3.8 or higher

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Update credentials in `config/settings.yaml` with your own username/password
```yaml
credentials:
  username: "your_username"
  password: "your_password"
```

## Running Tests

Run with parallel execution (default):
```bash
python main.py
```

Run sequentially:
```bash
python main.py --sequential
```

## Configuration

### settings.yaml

Contains API configuration and credentials:
- `api.base_url`: Mock API server URL
- `api.endpoints`: API endpoint paths
- `credentials`: Username and password for authentication
- `execution.parallel_workers`: Number of parallel threads

### testcases.yaml

Defines test suites and individual test cases:
- Each test case has 4 stages: pre_fetch, pre_validation, task, post_validation
- Stages can be enabled/disabled individually
- Target virtual service name is specified per test case

## Test Workflow

1. **Authentication**: Register and login to get Bearer token
2. **Mock Components**: Run SSH/RDP mock validations
3. **Pre-Fetcher**: Fetch tenants, virtual services, service engines
4. **Pre-Validation**: Find target VS and verify initial state
5. **Task/Trigger**: Execute PUT request to disable VS
6. **Post-Validation**: Verify VS is disabled

## Extending the Framework

Add new stages by:
1. Create a new stage class extending `BaseStage`
2. Implement the `execute()` method
3. Add the stage to `stages/__init__.py`
4. Reference it in TestRunner's `build_stages()` method

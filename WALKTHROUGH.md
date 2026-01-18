# AVI Load Balancer Test Framework - Detailed Walkthrough

This document explains how each part of the framework works.

---

## Project Structure Overview

```
banao/
├── config/           <- YAML configuration files
├── core/             <- Core utilities (API client, config loader, logging)
├── components/       <- Load Balancer API wrapper and mock connections
├── stages/           <- The 4 test stages (Pre-Fetch, Pre-Validation, Task, Post-Validation)
├── runner/           <- Test orchestrator with parallel execution
├── results/          <- Log files from test runs
└── main.py           <- Entry point
```

---

## How Configuration Works

### settings.yaml
This file contains all your API connection details:
- **base_url**: The mock API server URL
- **endpoints**: API paths for register, login, tenants, virtualservices, serviceengines
- **credentials**: Your username/password
- **execution**: Number of parallel workers, log level, output directory

### testcases.yaml
This file defines your test suites and test cases:
- Each test case has 4 stages that can be enabled/disabled
- You specify the target Virtual Service name
- For each stage, you define expected states and payloads

---

## Core Components Explained

### 1. ConfigLoader (core/config_loader.py)
This is a Singleton class that loads YAML files once and provides access throughout the framework.

Key methods:
- `get_api_config()`: Returns API settings (base URL, timeout, etc.)
- `get_credentials()`: Returns username/password
- `get_test_suites()`: Returns all test case definitions
- `get_execution_config()`: Returns parallel workers, log level

### 2. APIClient (core/api_client.py)
Handles all HTTP communication with the mock API.

Flow:
1. `register()` - Sends POST to /register with username/password
2. `login()` - Sends POST to /login with Basic Auth, receives Bearer token
3. Token is automatically added to all subsequent requests
4. `get()`, `put()`, `post()` methods handle API calls with retry logic

### 3. Logger (core/logger.py)
Creates log files in the results/ directory with timestamps.
- Console output for real-time monitoring
- File output for permanent record
- `@log_stage` decorator marks start/end of each test stage

---

## The 4 Test Stages

### Stage 1: Pre-Fetcher (stages/pre_fetcher.py)
Purpose: Gather baseline data before making changes.

What it does:
1. Fetches all tenants from /api/tenant
2. Fetches all virtual services from /api/virtualservice
3. Fetches all service engines from /api/serviceengine
4. Logs counts and names for each entity
5. Stores data in the shared context for later stages

### Stage 2: Pre-Validation (stages/pre_validation.py)
Purpose: Verify the target VS exists and is in the expected initial state.

What it does:
1. Searches all virtual services for one matching the target name
2. Extracts the UUID of the found VS
3. Validates that "enabled" = true (or whatever expected state you define)
4. Stores UUID in context for the Task stage

### Stage 3: Task/Trigger (stages/task_trigger.py)
Purpose: Execute the actual change operation.

What it does:
1. Gets target VS UUID from context
2. Sends PUT request to /api/virtualservice/{uuid}
3. Payload: {"enabled": false}
4. Logs the response

### Stage 4: Post-Validation (stages/post_validation.py)
Purpose: Verify the change was applied successfully.

What it does:
1. Sends GET request to /api/virtualservice/{uuid}
2. Validates that "enabled" = false
3. Reports pass/fail

---

## Mock Components (components/mock_connections.py)

These are placeholder classes that simulate SSH and RDP connections without real network calls.

### MockSSH
- `connect()`: Prints connection message
- `execute_command()`: Prints command, returns mock output
- `disconnect()`: Prints disconnect message

### MockRDP
- `connect()`: Prints RDP session message
- `take_screenshot()`: Returns fake path
- `run_powershell()`: Prints script, returns mock output
- `disconnect()`: Prints session close message

These demonstrate the framework's extensibility without requiring actual infrastructure.

---

## Test Runner (runner/test_runner.py)

The orchestrator that ties everything together.

### Initialization Flow
1. Load configuration from YAML files
2. Create API client with settings
3. Register user (if first time)
4. Login to get Bearer token
5. Create LoadBalancerAPI wrapper

### Test Execution Flow
1. Run mock component checks (SSH/RDP)
2. For each test suite:
   - For each test case:
     - Build stages based on YAML config
     - Execute stages in sequence
     - Stop on first failure
3. Print summary with pass/fail counts

### Parallel Execution
Uses Python's `ThreadPoolExecutor` to run multiple test cases simultaneously.
- Number of workers is configurable in settings.yaml
- Each test case runs independently
- Results are collected and summarized at the end

---

## Execution Flow Diagram

```
main.py
    |
    v
TestRunner.run()
    |
    ├── initialize()
    |       ├── Load YAML configs
    |       ├── Register user
    |       └── Login (get Bearer token)
    |
    ├── run_mock_components()
    |       ├── MockSSH.connect/execute/disconnect
    |       └── MockRDP.connect/run_powershell/disconnect
    |
    └── For each test suite:
            |
            └── run_parallel() or run_sequential()
                    |
                    └── For each test case:
                            |
                            ├── Stage 1: Pre-Fetcher
                            |       └── GET /api/tenant, virtualservice, serviceengine
                            |
                            ├── Stage 2: Pre-Validation
                            |       └── Find VS by name, validate enabled=true
                            |
                            ├── Stage 3: Task/Trigger
                            |       └── PUT /api/virtualservice/{uuid} {"enabled":false}
                            |
                            └── Stage 4: Post-Validation
                                    └── GET /api/virtualservice/{uuid}, validate enabled=false
```

---

## How to Customize

### Add a new test case
1. Edit `config/testcases.yaml`
2. Add a new entry under `test_cases` with your target VS name
3. Configure which stages to enable

### Change target Virtual Service
Edit `testcases.yaml` and change:
```yaml
target_vs_name: "your-vs-name-here"
```

### Run sequentially instead of parallel
```bash
python main.py --sequential
```

### Add new stage type
1. Create new file in stages/ extending BaseStage
2. Implement the `execute()` method
3. Add to stages/__init__.py exports
4. Reference in TestRunner.build_stages()

---

## Example Output

```
============================================================
AVI LOAD BALANCER TEST AUTOMATION FRAMEWORK
============================================================
Registering user...
Registration response: 200
Logging in...
Login successful, token acquired

Running mock component checks...
MOCK_SSH: Connecting to 192.168.1.100:22 as admin...
MOCK_SSH: Connection established successfully
MOCK_SSH: Executing command: show system status
MOCK_SSH: Disconnecting from 192.168.1.100
MOCK_RDP: Validating remote connection to 192.168.1.101:3389...
MOCK_RDP: Remote desktop session established
MOCK_RDP: Running PowerShell script: Get-Service...
MOCK_RDP: Closing session to 192.168.1.101

============================================================
EXECUTING: [TC001] Disable Backend Virtual Service
============================================================
==================== PRE-FETCHER STARTED ====================
Fetched 1 tenants
  - Tenant: admin
Fetched 25 virtual services
  - VS: backend-vs-t1r_1000-1
  - VS: backend-vs-t1r_1999-1
  ...
Fetched 25 service engines
  - SE: backendcloud_backend_se-se-mqiqh
  ...
==================== PRE-FETCHER COMPLETED ====================
==================== PRE-VALIDATION STARTED ====================
Looking for Virtual Service: backend-vs-t1r_1000-1
Found VS with UUID: virtualservice-2ccaddb9-a3be-458e-9ad5-c0be41ce28e3
==================== PRE-VALIDATION COMPLETED ====================
==================== TASK/TRIGGER STARTED ====================
Executing disable on VS: virtualservice-2ccaddb9-a3be-458e-9ad5-c0be41ce28e3
Payload: {'enabled': False}
Update successful. Response enabled=False
==================== TASK/TRIGGER COMPLETED ====================
==================== POST-VALIDATION STARTED ====================
Fetching VS virtualservice-... for post-validation...
Post-validation passed - VS successfully disabled
==================== POST-VALIDATION COMPLETED ====================

============================================================
TEST EXECUTION SUMMARY
============================================================
  [✓] TC001: Disable Backend Virtual Service - PASSED (0.85s)
  [✓] TC002: Parallel Disable Test - PASSED (0.72s)
------------------------------------------------------------
Total: 2 | Passed: 2 | Failed: 0
============================================================
```

---

## Key Technical Decisions

1. **Singleton ConfigLoader**: Ensures config is loaded once and shared
2. **Retry with exponential backoff**: Handles transient network issues
3. **ThreadPoolExecutor for parallelism**: Standard library, no extra dependencies
4. **Context dict passed between stages**: Allows stages to share data (like UUID)
5. **Decorator pattern for logging**: Clean separation of concerns
6. **Abstract base classes**: Makes adding new stages straightforward

# API Probe Tool - Test Suite

This directory contains the test suite for the API Probe Tool, including a mock API server for testing without external dependencies.

## Files

- **`test_apiprobe.py`** - Main test suite that tests the API probe tool functionality
- **`mock_api_server.py`** - Mock API server that simulates API responses for testing
- **`run_tests.py`** - Simple test runner script for clean test execution

## Features

### Mock API Server
- **Health Check Endpoint**: `GET /health` - Returns server status
- **POST Endpoint**: `POST /` - Accepts JSON with `prompt` field and returns mock responses
- **CORS Support**: Handles preflight requests and cross-origin requests
- **Realistic Responses**: Simulates actual API response format with delays

### Test Suite
- **File Validation**: Checks that all required project files exist
- **Mock Server Testing**: Verifies mock server health and functionality
- **API Probe Testing**: Tests the actual API probe tool with the mock server
- **Command Testing**: Tests help and version commands
- **Windows Compatibility**: Handles console encoding issues on Windows

## Running Tests

### Option 1: Direct Test Execution
```bash
python tests/test_apiprobe.py
```

### Option 2: Using Test Runner (Recommended)
```bash
python tests/run_tests.py
```

The test runner provides cleaner output by capturing all output and avoiding console encoding issues.

## Test Results

The test suite validates:

1. **Project Files**: Ensures all required files exist
2. **Mock Server**: Verifies the mock server starts and responds correctly
3. **API Functionality**: Tests the probe tool with the mock server
4. **Command Interface**: Tests help and version commands
5. **Integration**: Ensures the tool can communicate with APIs

## Mock Server Details

The mock server runs on `http://localhost:8000` and provides:

- **Response Format**: OpenAI-compatible response structure
- **Request Handling**: Accepts POST requests with JSON payloads
- **Error Handling**: Returns appropriate HTTP status codes
- **Performance Simulation**: Adds realistic delays to simulate API processing

## Troubleshooting

### Windows Console Issues
If you see Unicode encoding errors on Windows, this is a known issue with the Rich library and doesn't affect test functionality. Use the `run_tests.py` script for cleaner output.

### Port Conflicts
If port 8000 is already in use, the mock server will fail to start. The test will detect this and report the failure.

### Dependencies
Ensure all requirements are installed:
```bash
pip install -r requirements.txt
```

## Example Test Output

```
API Probe Tool - Test Suite
============================================================

Checking Project Files
==================================================
[OK] apiprobe.py exists
[OK] requirements.txt exists
[OK] README.md exists

[INFO] Starting Mock API Server...
[OK] Mock server started on port 8000

Testing Mock Server Health
==================================================
[OK] Mock server health check passed
   Status: healthy
   Timestamp: 1755923723

Testing Mock Server POST Endpoint
==================================================
[OK] Mock server POST request successful
   Response ID: mock_response_123
   Model: mock-model
   Content: Mock response to: Test prompt for mock server

Testing API Probe Tool Basic Functionality
==================================================
Running command: python apiprobe.py probe --api-url http://localhost:8000 --prompt "Test message from mock server" --requests 2 --verbose
[OK] Test passed successfully!
[OK] Mock server response detected in output

Testing Help Functionality
==================================================
[OK] Help command works!

Testing Version Command
==================================================
[OK] Version command works!

============================================================
Test suite completed!

Test Results: 3/3 tests passed
All tests passed successfully!

[CLEANUP] Cleaning up...
```

## Integration with CI/CD

The test suite is designed to work in automated environments and can be integrated into CI/CD pipelines. The mock server runs in a separate thread and automatically cleans up when tests complete.

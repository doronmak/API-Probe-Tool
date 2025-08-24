# API Probe Tool 🚀

A professional command-line tool for measuring API endpoint performance, built with [Typer](https://typer.tiangolo.com/) and Python.

# demo image
![API probe tool](images/screenshot.png)

## Features

- **Sequential Request Processing**: Sends requests one at a time (RPS = 1 by default)
- **End-to-End Latency Measurement**: Precise timing from request start to completion
- **Multiple Output Formats**: CSV and JSON export options
- **Beautiful CLI Interface**: Rich terminal output with progress bars and tables
- **Configurable Parameters**: Flexible API endpoint configuration
- **Professional Error Handling**: Comprehensive error reporting and validation

## Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd API-Probe-Tool

# Install dependencies
pip install -r requirements.txt

# Test with mock server
python tests/run_tests.py

# Run a quick probe
python apiprobe.py probe \
  --api-url http://localhost:8000 \
  --prompt "Hello world" \
  --requests 3
```

## Installation

### Prerequisites

- Python 3.8+
- pip package manager

### Setup

1. **Clone or download the project**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Available Commands

The tool provides two main commands:

- **`probe`**: Main command for sending API requests and measuring performance
- **`version`**: Display version information

### Basic Command

```bash
python apiprobe.py probe \
  --api-url http://localhost:8000/v1/chat/completions \
  --prompt "Hello world" \
  --requests 5
```

### Command Options

| Option | Short | Required | Description |
|--------|-------|----------|-------------|
| `--api-url` | `-u` | ✅ | Full API endpoint URL |
| `--prompt` | `-p` | ✅ | Text prompt to send |
| `--requests` | `-r` | ✅ | Number of requests to send |
| `--api-token` | `-t` | ❌ | Authentication token |
| `--rps` | | ❌ | Requests per second (default: 1) |
| `--output` | `-o` | ❌ | Output format: csv, json, or both |
| `--timeout` | | ❌ | Request timeout in seconds (default: 30) |
| `--verbose` | `-v` | ❌ | Verbose output |
| `--help` | `-h` | ❌ | Show help message |

### Examples

#### Basic API Test
```bash
python apiprobe.py probe \
  --api-url https://api.example.com/chat \
  --prompt "What is the weather today?" \
  --requests 10
```

#### With Authentication
```bash
python apiprobe.py probe \
  --api-url https://api.openai.com/v1/chat/completions \
  --api-token "sk-your-token-here" \
  --prompt "Explain quantum computing" \
  --requests 5 \
  --verbose
```

#### Custom Output Format
```bash
python apiprobe.py probe \
  --api-url http://localhost:8000/api \
  --prompt "Test message" \
  --requests 3 \
  --output csv
```

#### With Custom Timeout
```bash
python apiprobe.py probe \
  --api-url https://api.example.com/chat \
  --prompt "Long processing request" \
  --requests 5 \
  --timeout 60
```

#### Show Version Information
```bash
python apiprobe.py version
```

## Output

### Console Display
The tool provides real-time progress updates and beautiful result tables:

```
Starting API probe with 5 requests at 1 RPS...

════════════════════════════════════════════════════════════════
API Probe Results
Request #  Start Time (ms)  Latency (ms)  Status  Result
    1           1234567890        850      200    ✅ Success
    2           1234568890        920      200    ✅ Success
════════════════════════════════════════════════════════════════
```

### CSV Output (metrics.csv)
```csv
request_number,start_time_ms,total_time_ms,status_code
1,1234567890,850,200
2,1234568890,920,200
```

### JSON Output (metrics.json)
Complete results including configuration, individual request data, and summary statistics.

## Core Requirements Compliance

✅ **Sequential Processing**: Requests sent one at a time  
✅ **RPS = 1**: Default rate of 1 request per second  
✅ **Non-streaming**: All requests use `stream: false`  
✅ **E2E Latency**: Precise timing measurement  
✅ **CSV Export**: Results saved to metrics.csv  
✅ **Synchronous**: No async, threads, or concurrency  
✅ **Simple HTTP Client**: Uses Python requests library  

## Bonus Features

🚀 **Configurable RPS**: Support for higher request rates  
🎨 **Rich Terminal Output**: Beautiful tables and progress bars  
📊 **Multiple Export Formats**: CSV, JSON, or both  
🔍 **Verbose Mode**: Detailed request-by-request output  
⚡ **Progress Tracking**: Real-time progress indicators  
📈 **Statistics**: Min, max, average latency calculations  

## Error Handling

The tool gracefully handles various error scenarios:
- Network timeouts and connection errors
- Invalid API responses
- Configuration validation errors
- File I/O issues

### Common Error Scenarios
- **Timeout Errors**: Requests exceeding the specified timeout value
- **Connection Errors**: Network connectivity issues or unreachable endpoints
- **Authentication Errors**: Invalid or expired API tokens
- **Rate Limiting**: API endpoints that reject requests due to rate limits
- **Invalid URLs**: Malformed API endpoint URLs

All errors are logged with detailed information and the tool continues processing remaining requests where possible.

## Development

### Project Structure
```
API-Probe-Tool/
├── apiprobe.py          # Main CLI application
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── tests/              # Test suite and mock server
│   ├── test_apiprobe.py    # Main test suite
│   ├── mock_api_server.py  # Mock API server for testing
│   └── run_tests.py        # Test runner script
└── metrics.csv         # Generated output (after running)
```

### Dependencies
- **typer**: CLI framework with type hints
- **requests**: HTTP client library
- **rich**: Beautiful terminal output
- **pydantic**: Data validation and settings
- **python-dotenv**: Environment variable support

### Testing
The project includes a comprehensive test suite:
- **Unit Tests**: Test individual components and functions
- **Integration Tests**: Test the complete workflow with a mock API server
- **Mock Server**: Simulates API responses for testing without external dependencies

Run tests with:
```bash
python tests/run_tests.py
```

### Mock API Server
For testing purposes, the project includes a mock API server that simulates real API responses:
- **Endpoint**: `http://localhost:8000`
- **Health Check**: `GET /health`
- **API Endpoint**: `POST /` (accepts JSON with `prompt` field)
- **Response Format**: OpenAI-compatible response structure

Start the mock server manually:
```bash
python tests/mock_api_server.py
```


---

**Built with ❤️ using [Typer](https://typer.tiangolo.com/)**

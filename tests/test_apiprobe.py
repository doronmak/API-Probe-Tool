#!/usr/bin/env python3
"""
Test script for API Probe Tool

This script demonstrates how to use the API probe tool programmatically
and can be used for testing different configurations using a local mock server.
"""

import subprocess
import sys
import time
import threading
import requests
import os
from pathlib import Path
from unittest.mock import patch

# Import the mock server
sys.path.append(str(Path(__file__).parent))
from mock_api_server import run_mock_server

# Handle Windows console encoding issues
if os.name == 'nt':
    # Use simple text instead of emojis on Windows
    SUCCESS_ICON = "[OK]"
    ERROR_ICON = "[ERROR]"
    WARNING_ICON = "[WARN]"
    INFO_ICON = "[INFO]"
    CLEANUP_ICON = "[CLEANUP]"
else:
    SUCCESS_ICON = "✅"
    ERROR_ICON = "❌"
    WARNING_ICON = "⚠️"
    INFO_ICON = "🔧"
    CLEANUP_ICON = "🧹"

class MockServerManager:
    """Manages the mock API server for testing."""
    
    def __init__(self, port=8000):
        self.port = port
        self.server_thread = None
        self.server_running = False
    
    def start_server(self):
        """Start the mock server in a separate thread."""
        if not self.server_running:
            self.server_thread = threading.Thread(
                target=run_mock_server, 
                args=(self.port,),
                daemon=True
            )
            self.server_thread.start()
            
            # Wait for server to be ready
            max_attempts = 10
            for attempt in range(max_attempts):
                try:
                    response = requests.get(f"http://localhost:{self.port}/health", timeout=1)
                    if response.status_code == 200:
                        self.server_running = True
                        print(f"{SUCCESS_ICON} Mock server started on port {self.port}")
                        break
                except requests.RequestException:
                    time.sleep(0.5)
                    continue
            
            if not self.server_running:
                raise RuntimeError("Failed to start mock server")
    
    def stop_server(self):
        """Stop the mock server."""
        if self.server_running:
            try:
                requests.get(f"http://localhost:{self.port}/health", timeout=1)
                # Server will be stopped when the main thread exits
                self.server_running = False
            except:
                pass

def test_basic_functionality(mock_server):
    """Test basic probe functionality with the mock endpoint."""
    print("Testing API Probe Tool Basic Functionality")
    print("=" * 50)
    
    # Test command using local mock server
    cmd = [
        sys.executable, "apiprobe.py", "probe",
        "--api-url", f"http://localhost:{mock_server.port}",
        "--prompt", "Test message from mock server",
        "--requests", "2",
        "--verbose"
    ]
    
    try:
        print(f"Running command: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print(f"{SUCCESS_ICON} Test passed successfully!")
            print("\nOutput:")
            print(result.stdout)
            
            # Verify the output contains expected content
            if "Mock response to:" in result.stdout:
                print(f"{SUCCESS_ICON} Mock server response detected in output")
            else:
                print(f"{WARNING_ICON} Mock server response not found in output")
                
        else:
            print(f"{ERROR_ICON} Test failed!")
            print("Error output:")
            print(result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print(f"{ERROR_ICON} Test timed out after 30 seconds")
        return False
    except Exception as e:
        print(f"{ERROR_ICON} Test error: {e}")
        return False
    
    return True

def test_mock_server_health():
    """Test that the mock server is responding correctly."""
    print("\nTesting Mock Server Health")
    print("=" * 50)
    
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print(f"{SUCCESS_ICON} Mock server health check passed")
            health_data = response.json()
            print(f"   Status: {health_data.get('status')}")
            print(f"   Timestamp: {health_data.get('timestamp')}")
            return True
        else:
            print(f"{ERROR_ICON} Mock server health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"{ERROR_ICON} Mock server health check error: {e}")
        return False

def test_mock_server_post():
    """Test that the mock server can handle POST requests."""
    print("\nTesting Mock Server POST Endpoint")
    print("=" * 50)
    
    try:
        test_data = {"prompt": "Test prompt for mock server"}
        response = requests.post(
            "http://localhost:8000",
            json=test_data,
            timeout=5
        )
        
        if response.status_code == 200:
            print(f"{SUCCESS_ICON} Mock server POST request successful")
            response_data = response.json()
            print(f"   Response ID: {response_data.get('id')}")
            print(f"   Model: {response_data.get('model')}")
            print(f"   Content: {response_data.get('choices', [{}])[0].get('message', {}).get('content', 'N/A')}")
            return True
        else:
            print(f"{ERROR_ICON} Mock server POST request failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"{ERROR_ICON} Mock server POST test error: {e}")
        return False

def test_help():
    """Test help functionality."""
    print("\nTesting Help Functionality")
    print("=" * 50)
    
    cmd = [sys.executable, "apiprobe.py", "--help"]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print(f"{SUCCESS_ICON} Help command works!")
            print("\nHelp output:")
            print(result.stdout[:500] + "..." if len(result.stdout) > 500 else result.stdout)
            return True
        else:
            print(f"{ERROR_ICON} Help command failed!")
            return False
            
    except Exception as e:
        print(f"{ERROR_ICON} Help test error: {e}")
        return False

def test_version():
    """Test version command."""
    print("\nTesting Version Command")
    print("=" * 50)
    
    cmd = [sys.executable, "apiprobe.py", "version"]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print(f"{SUCCESS_ICON} Version command works!")
            print("Version output:")
            print(result.stdout)
            return True
        else:
            print(f"{ERROR_ICON} Version command failed!")
            return False
            
    except Exception as e:
        print(f"{ERROR_ICON} Version test error: {e}")
        return False

def check_files():
    """Check if required files exist."""
    print("\nChecking Project Files")
    print("=" * 50)
    
    required_files = [
        "apiprobe.py",
        "requirements.txt",
        "README.md"
    ]
    
    all_files_exist = True
    for file in required_files:
        if Path(file).exists():
            print(f"{SUCCESS_ICON} {file} exists")
        else:
            print(f"{ERROR_ICON} {file} missing")
            all_files_exist = False
    
    return all_files_exist

def main():
    """Run all tests."""
    print("API Probe Tool - Test Suite")
    print("=" * 60)
    
    # Check files
    files_ok = check_files()
    
    # Initialize mock server
    mock_server = MockServerManager(port=8000)
    
    try:
        # Start mock server
        print(f"\n{INFO_ICON} Starting Mock API Server...")
        mock_server.start_server()
        
        # Wait a moment for server to fully start
        time.sleep(1)
        
        # Test mock server functionality
        mock_health_ok = test_mock_server_health()
        mock_post_ok = test_mock_server_post()
        
        if not (mock_health_ok and mock_post_ok):
            print(f"{ERROR_ICON} Mock server tests failed. Cannot proceed with API probe tests.")
            return
        
        # Test basic functionality
        basic_test_ok = test_basic_functionality(mock_server)
        
        # Test help
        help_test_ok = test_help()
        
        # Test version
        version_test_ok = test_version()
        
        # Summary
        print("\n" + "=" * 60)
        print("Test suite completed!")
        
        tests_passed = sum([basic_test_ok, help_test_ok, version_test_ok])
        total_tests = 3
        
        print(f"\nTest Results: {tests_passed}/{total_tests} tests passed")
        
        if tests_passed == total_tests:
            print("All tests passed successfully!")
        else:
            print("Some tests failed. Check the output above for details.")
        
        print("\nTo run the tool manually:")
        print("python apiprobe.py probe --help")
        
    except Exception as e:
        print(f"{ERROR_ICON} Test suite error: {e}")
    finally:
        # Cleanup
        print(f"\n{CLEANUP_ICON} Cleaning up...")
        mock_server.stop_server()

if __name__ == "__main__":
    main()

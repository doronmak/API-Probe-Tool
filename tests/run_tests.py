#!/usr/bin/env python3
"""
Simple test runner for API Probe Tool

This script runs the tests with proper output handling to avoid
console encoding issues on Windows.
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Run the test suite."""
    # Change to the project root directory
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    print("Running API Probe Tool Tests...")
    print("=" * 50)
    
    # Run the test with output capture to avoid console issues
    try:
        result = subprocess.run(
            [sys.executable, "tests/test_apiprobe.py"],
            capture_output=True,
            text=True,
            timeout=120  # 2 minutes timeout
        )
        
        if result.returncode == 0:
            print("All tests completed successfully!")
            print("\nTest output:")
            print(result.stdout)
        else:
            print("Tests completed with errors!")
            print("\nTest output:")
            print(result.stdout)
            if result.stderr:
                print("\nError output:")
                print(result.stderr)
                
    except subprocess.TimeoutExpired:
        print("Tests timed out after 2 minutes")
    except Exception as e:
        print(f"Error running tests: {e}")

if __name__ == "__main__":
    main()

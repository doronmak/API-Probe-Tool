#!/usr/bin/env python3
"""
Mock API Server for testing API Probe Tool

This simple server responds to POST requests and can be used to test
the API probe functionality without external dependencies.
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import time
import threading
from urllib.parse import urlparse, parse_qs

class MockAPIHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        """Handle POST requests."""
        # Parse the request
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            request_data = json.loads(post_data.decode('utf-8'))
            prompt = request_data.get('prompt', 'No prompt provided')
            
            # Simulate some processing time
            time.sleep(0.1)
            
            # Create a mock response
            response_data = {
                'id': 'mock_response_123',
                'object': 'chat.completion',
                'created': int(time.time()),
                'model': 'mock-model',
                'choices': [{
                    'index': 0,
                    'message': {
                        'role': 'assistant',
                        'content': f'Mock response to: {prompt}'
                    },
                    'finish_reason': 'stop'
                }],
                'usage': {
                    'prompt_tokens': len(prompt.split()),
                    'completion_tokens': 10,
                    'total_tokens': len(prompt.split()) + 10
                }
            }
            
            # Send response
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response_json = json.dumps(response_data, indent=2)
            self.wfile.write(response_json.encode('utf-8'))
            
        except json.JSONDecodeError:
            self.send_response(400)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            error_response = {'error': 'Invalid JSON'}
            self.wfile.write(json.dumps(error_response).encode('utf-8'))
    
    def do_GET(self):
        """Handle GET requests for health checks."""
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            health_response = {'status': 'healthy', 'timestamp': int(time.time())}
            self.wfile.write(json.dumps(health_response).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests."""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()
    
    def log_message(self, format, *args):
        """Override to reduce logging noise."""
        pass

def run_mock_server(port=8000):
    """Run the mock API server."""
    server_address = ('', port)
    httpd = HTTPServer(server_address, MockAPIHandler)
    print(f"Mock API server running on http://localhost:{port}")
    print("Press Ctrl+C to stop the server")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down mock server...")
        httpd.shutdown()

if __name__ == "__main__":
    run_mock_server()

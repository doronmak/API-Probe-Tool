#!/usr/bin/env python3
"""
API Probe Tool - A professional CLI tool for measuring API endpoint performance.

This tool sends sequential requests to a configurable API endpoint at a fixed rate
and measures end-to-end latency, saving results to CSV format.
"""

import csv
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

import typer
import requests
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.panel import Panel
from pydantic import BaseModel, HttpUrl, field_validator

# Initialize Typer app and Rich console
app = typer.Typer(
    name="apiprobe",
    help="Professional API performance testing tool",
    add_completion=False,
    rich_markup_mode="rich"
)
console = Console()


class ProbeConfig(BaseModel):
    """Configuration model for API probe settings."""
    api_url: HttpUrl
    api_token: Optional[str] = None
    prompt: str
    requests: int
    rps: int = 1
    
    @field_validator('requests')
    @classmethod
    def validate_requests(cls, v):
        if v < 1:
            raise ValueError('Number of requests must be at least 1')
        return v
    
    @field_validator('rps')
    @classmethod
    def validate_rps(cls, v):
        if v < 1:
            raise ValueError('RPS must be at least 1')
        return v


class RequestResult(BaseModel):
    """Model for storing individual request results."""
    request_number: int
    start_time_ms: int
    end_time_ms: int
    total_time_ms: int
    status_code: int
    success: bool
    error_message: Optional[str] = None


class ProbeResults(BaseModel):
    """Model for storing all probe results."""
    config: ProbeConfig
    results: list[RequestResult]
    summary: Dict[str, Any]
    
    @property
    def total_requests(self) -> int:
        return len(self.results)
    
    @property
    def successful_requests(self) -> int:
        return sum(1 for r in self.results if r.success)
    
    @property
    def failed_requests(self) -> int:
        return self.total_requests - self.successful_requests
    
    @property
    def average_latency_ms(self) -> float:
        if not self.results:
            return 0.0
        return sum(r.total_time_ms for r in self.results) / len(self.results)
    
    @property
    def min_latency_ms(self) -> int:
        if not self.results:
            return 0
        return min(r.total_time_ms for r in self.results)
    
    @property
    def max_latency_ms(self) -> int:
        if not self.results:
            return 0
        return max(r.total_time_ms for r in self.results)


def send_request(
    url: str, 
    prompt: str, 
    token: Optional[str] = None,
    timeout: int = 30
) -> tuple[int, bool, Optional[str]]:
    """
    Send a single HTTP request to the API endpoint.
    
    Args:
        url: API endpoint URL
        prompt: Text prompt to send
        token: Optional authentication token
        timeout: Request timeout in seconds
        
    Returns:
        Tuple of (status_code, success, error_message)
    """
    headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'APIProbe/1.0'
    }
    
    if token:
        headers['Authorization'] = f'Bearer {token}'
    
    payload = {"messages": [{ "content": prompt, "role": "user" }]}
    
    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=timeout
        )
        return response.status_code, True, None
    except requests.exceptions.Timeout:
        return 0, False, "Request timeout"
    except requests.exceptions.ConnectionError:
        return 0, False, "Connection error"
    except requests.exceptions.RequestException as e:
        return 0, False, str(e)
    except Exception as e:
        return 0, False, f"Unexpected error: {str(e)}"


def save_csv_results(results: list[RequestResult], filename: str = "metrics.csv"):
    """Save results to CSV file."""
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['request_number', 'start_time_ms', 'total_time_ms', 'status_code']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for result in results:
            writer.writerow({
                'request_number': result.request_number,
                'start_time_ms': result.start_time_ms,
                'total_time_ms': result.total_time_ms,
                'status_code': result.status_code
            })


def save_json_results(results: ProbeResults, filename: str = "metrics.json"):
    """Save complete results to JSON file."""
    with open(filename, 'w', encoding='utf-8') as jsonfile:
        json.dump(results.model_dump(), jsonfile, indent=2, default=str)


def display_results(results: ProbeResults):
    """Display results in a beautiful Rich table."""
    # Create results table
    table = Table(title="API Probe Results", show_header=True, header_style="bold magenta")
    table.add_column("Request #", style="cyan", justify="center")
    table.add_column("Start Time (ms)", style="green", justify="right")
    table.add_column("Latency (ms)", style="yellow", justify="right")
    table.add_column("Status", style="blue", justify="center")
    table.add_column("Result", style="white")
    
    for result in results.results:
        status_color = "green" if result.success else "red"
        result_text = "✅ Success" if result.success else f"❌ {result.error_message}"
        
        table.add_row(
            str(result.request_number),
            str(result.start_time_ms),
            str(result.total_time_ms),
            f"[{status_color}]{result.status_code}[/{status_color}]",
            result_text
        )
    
    console.print(table)
    
    # Display summary
    summary_table = Table(title="Summary Statistics", show_header=True, header_style="bold green")
    summary_table.add_column("Metric", style="cyan")
    summary_table.add_column("Value", style="yellow", justify="right")
    
    summary_table.add_row("Total Requests", str(results.total_requests))
    summary_table.add_row("Successful", str(results.successful_requests))
    summary_table.add_row("Failed", str(results.failed_requests))
    summary_table.add_row("Success Rate", f"{(results.successful_requests/results.total_requests)*100:.1f}%")
    summary_table.add_row("Average Latency", f"{results.average_latency_ms:.1f} ms")
    summary_table.add_row("Min Latency", f"{results.min_latency_ms} ms")
    summary_table.add_row("Max Latency", f"{results.max_latency_ms} ms")
    
    console.print(summary_table)


@app.command()
def probe(
    api_url: str = typer.Option(..., "--api-url", "-u", help="Full API endpoint URL"),
    api_token: Optional[str] = typer.Option(None, "--api-token", "-t", help="Authentication token"),
    prompt: str = typer.Option(..., "--prompt", "-p", help="Text prompt to send"),
    requests: int = typer.Option(..., "--requests", "-r", help="Number of requests to send"),
    rps: int = typer.Option(1, "--rps", help="Requests per second (default: 1)"),
    output_format: str = typer.Option("both", "--output", "-o", help="Output format: csv, json, or both"),
    timeout: int = typer.Option(30, "--timeout", help="Request timeout in seconds"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output")
):
    """
    Send sequential API requests and measure performance metrics.
    
    This tool sends non-streaming requests one at a time at the specified rate,
    measures end-to-end latency, and saves results to CSV/JSON files.
    """
    try:
        # Validate and create configuration
        config = ProbeConfig(
            api_url=api_url,
            api_token=api_token,
            prompt=prompt,
            requests=requests,
            rps=rps
        )
        
        # Display configuration
        if verbose:
            console.print(Panel(
                f"[bold]Configuration:[/bold]\n"
                f"API URL: {config.api_url}\n"
                f"Token: {'***' if config.api_token else 'None'}\n"
                f"Prompt: {config.prompt[:50]}{'...' if len(config.prompt) > 50 else ''}\n"
                f"Requests: {config.requests}\n"
                f"RPS: {config.rps}",
                title="Probe Configuration",
                border_style="blue"
            ))
        
        # Validate RPS constraint for core requirements
        if rps != 1:
            console.print("[yellow]Warning: Core requirements specify RPS = 1. Higher values are bonus features.[/yellow]")
        
        console.print(f"\n[bold green]Starting API probe with {requests} requests at {rps} RPS...[/bold green]\n")
        
        # Initialize results storage
        probe_results = []
        start_time = time.time()
        
        # Calculate delay between requests
        delay = 1.0 / rps if rps > 0 else 0
        
        # Send requests sequentially
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Sending requests...", total=requests)
            
            for i in range(requests):
                request_start = time.time()
                request_start_ms = int(request_start * 1000)
                
                # Update progress
                progress.update(task, description=f"Request {i+1}/{requests}")
                
                # Send request
                status_code, success, error_message = send_request(
                    str(config.api_url),
                    config.prompt,
                    config.api_token,
                    timeout
                )
                
                # Record end time
                request_end = time.time()
                request_end_ms = int(request_end * 1000)
                total_time_ms = request_end_ms - request_start_ms
                
                # Create result
                result = RequestResult(
                    request_number=i + 1,
                    start_time_ms=request_start_ms,
                    end_time_ms=request_end_ms,
                    total_time_ms=total_time_ms,
                    status_code=status_code,
                    success=success,
                    error_message=error_message
                )
                
                probe_results.append(result)
                
                # Display result
                if verbose:
                    status_icon = "✅" if success else "❌"
                    console.print(f"Request {i+1}: {total_time_ms} ms, status {status_code} {status_icon}")
                
                # Update progress
                progress.advance(task)
                
                # Wait for next request (respecting RPS)
                if i < requests - 1:  # Don't wait after the last request
                    time.sleep(delay)
        
        # Calculate total time
        total_time = time.time() - start_time
        
        # Create results object
        results = ProbeResults(
            config=config,
            results=probe_results,
            summary={
                "total_time_seconds": total_time,
                "actual_rps": requests / total_time if total_time > 0 else 0
            }
        )
        
        # Display results
        console.print("\n" + "="*60)
        display_results(results)
        console.print("="*60)
        
        # Save results
        if output_format.lower() in ["csv", "both"]:
            save_csv_results(probe_results)
            console.print(f"\n[green]CSV results saved to: metrics.csv[/green]")
        
        if output_format.lower() in ["json", "both"]:
            save_json_results(results)
            console.print(f"[green]JSON results saved to: metrics.json[/green]")
        
        console.print(f"\n[bold green]Probe completed in {total_time:.2f} seconds![/bold green]")
        
    except Exception as e:
        console.print(f"\n[bold red]Error: {str(e)}[/bold red]")
        raise typer.Exit(1)


@app.command()
def version():
    """Show version information."""
    console.print("[bold blue]API Probe Tool v1.0.0[/bold blue]")
    console.print("Professional API performance testing tool built with Typer")


if __name__ == "__main__":
    app()

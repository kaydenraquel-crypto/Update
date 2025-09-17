#!/usr/bin/env python3
"""
Test runner script for NovaSignal Desktop.
Provides convenient test execution with various options.
"""
import sys
import subprocess
import argparse
from pathlib import Path


def run_command(cmd, description=""):
    """Run a command and return the result."""
    if description:
        print(f"\n[TEST] {description}")
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False)
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(description="NovaSignal Test Runner")
    parser.add_argument("--unit", action="store_true", help="Run unit tests only")
    parser.add_argument("--integration", action="store_true", help="Run integration tests only")
    parser.add_argument("--api", action="store_true", help="Run API tests only")
    parser.add_argument("--smoke", action="store_true", help="Run smoke tests only")
    parser.add_argument("--slow", action="store_true", help="Include slow tests")
    parser.add_argument("--coverage", action="store_true", help="Run with coverage report")
    parser.add_argument("--parallel", "-j", type=int, help="Run tests in parallel")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--quiet", "-q", action="store_true", help="Quiet output")
    parser.add_argument("--failfast", "-x", action="store_true", help="Stop on first failure")
    parser.add_argument("--pattern", "-k", help="Run tests matching pattern")
    parser.add_argument("--html-report", help="Generate HTML coverage report")
    parser.add_argument("test_path", nargs="?", help="Specific test file or directory")

    args = parser.parse_args()

    # Build pytest command
    cmd = ["python", "-m", "pytest"]

    # Add test path if specified
    if args.test_path:
        cmd.append(args.test_path)

    # Add markers for test selection
    markers = []
    if args.unit:
        markers.append("unit")
    if args.integration:
        markers.append("integration")
    if args.api:
        markers.append("api")
    if args.smoke:
        markers.append("smoke")

    if markers:
        cmd.extend(["-m", " or ".join(markers)])

    # Exclude slow tests unless explicitly requested
    if not args.slow and not any([args.unit, args.integration, args.api, args.smoke]):
        cmd.extend(["-m", "not slow"])

    # Add coverage options
    if args.coverage:
        cmd.extend([
            "--cov=backend",
            "--cov=supernova",
            "--cov=nova_trader",
            "--cov-report=term-missing",
            "--cov-report=xml",
        ])

        if args.html_report:
            cmd.extend([f"--cov-report=html:{args.html_report}"])

    # Add parallel execution
    if args.parallel:
        cmd.extend(["-n", str(args.parallel)])

    # Add verbosity options
    if args.verbose:
        cmd.append("-v")
    if args.quiet:
        cmd.append("-q")

    # Add other options
    if args.failfast:
        cmd.append("-x")
    if args.pattern:
        cmd.extend(["-k", args.pattern])

    # Execute tests
    print(f"[TEST] Running NovaSignal test suite...")
    success = run_command(cmd)

    if success:
        print("\n[SUCCESS] All tests passed!")
        return 0
    else:
        print("\n[FAILED] Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
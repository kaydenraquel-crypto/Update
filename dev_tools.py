#!/usr/bin/env python3
"""
Unified development tooling script for NovaSignal Desktop.
Provides consistent code formatting, linting, and quality checks across all components.
"""
import os
import sys
import subprocess
import argparse
from pathlib import Path
from typing import List, Optional


class DevTools:
    """Unified development tools runner."""

    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).parent
        self.python_dirs = [
            "backend",
            "supernova",
            "nova_trader",
            "tests",
        ]
        self.js_dirs = [
            "webapp/src",
        ]

    def run_command(self, cmd: List[str], cwd: Optional[Path] = None, use_poetry: bool = True) -> bool:
        """Run a command and return success status."""
        try:
            # Use Poetry for Python commands when in the main project
            if use_poetry and cwd is None and cmd[0] == "python":
                cmd = ["python", "-m", "poetry", "run"] + cmd[1:]

            print(f"Running: {' '.join(cmd)}")
            result = subprocess.run(
                cmd,
                cwd=cwd or self.project_root,
                check=True,
                capture_output=False
            )
            return result.returncode == 0
        except subprocess.CalledProcessError as e:
            print(f"Command failed with exit code {e.returncode}")
            return False
        except FileNotFoundError:
            print(f"Command not found: {cmd[0]}")
            return False

    def format_python(self) -> bool:
        """Format Python code with Black and isort."""
        print("\n[PYTHON] Formatting Python code...")
        success = True

        # Run Black
        for directory in self.python_dirs:
            dir_path = self.project_root / directory
            if dir_path.exists():
                print(f"  Running Black on {directory}/")
                if not self.run_command(["python", "-m", "black", str(dir_path)]):
                    success = False

        # Run isort
        for directory in self.python_dirs:
            dir_path = self.project_root / directory
            if dir_path.exists():
                print(f"  Running isort on {directory}/")
                if not self.run_command(["python", "-m", "isort", str(dir_path)]):
                    success = False

        return success

    def lint_python(self) -> bool:
        """Lint Python code with flake8."""
        print("\n[LINT] Linting Python code...")
        success = True

        for directory in self.python_dirs:
            dir_path = self.project_root / directory
            if dir_path.exists():
                print(f"  Running flake8 on {directory}/")
                if not self.run_command(["python", "-m", "flake8", str(dir_path)]):
                    success = False

        return success

    def format_javascript(self) -> bool:
        """Format JavaScript/TypeScript code with Prettier."""
        print("\n[JS] Formatting JavaScript/TypeScript code...")

        webapp_dir = self.project_root / "webapp"
        if not webapp_dir.exists():
            print("  Webapp directory not found, skipping JS formatting")
            return True

        return self.run_command(["npm", "run", "format"], cwd=webapp_dir, use_poetry=False)

    def lint_javascript(self) -> bool:
        """Lint JavaScript/TypeScript code with ESLint."""
        print("\n[LINT] Linting JavaScript/TypeScript code...")

        webapp_dir = self.project_root / "webapp"
        if not webapp_dir.exists():
            print("  Webapp directory not found, skipping JS linting")
            return True

        return self.run_command(["npm", "run", "lint"], cwd=webapp_dir, use_poetry=False)

    def type_check_javascript(self) -> bool:
        """Type check TypeScript code."""
        print("\n[TYPE] Type checking TypeScript code...")

        webapp_dir = self.project_root / "webapp"
        if not webapp_dir.exists():
            print("  Webapp directory not found, skipping type checking")
            return True

        return self.run_command(["npm", "run", "type-check"], cwd=webapp_dir, use_poetry=False)

    def run_python_tests(self) -> bool:
        """Run Python tests with pytest."""
        print("\n[TEST] Running Python tests...")
        return self.run_command(["python", "-m", "pytest", "tests/", "-v"])

    def run_javascript_tests(self) -> bool:
        """Run JavaScript/TypeScript tests."""
        print("\n[TEST] Running JavaScript tests...")

        webapp_dir = self.project_root / "webapp"
        if not webapp_dir.exists():
            print("  Webapp directory not found, skipping JS tests")
            return True

        return self.run_command(["npm", "run", "test:run"], cwd=webapp_dir, use_poetry=False)

    def security_scan(self) -> bool:
        """Run security scans."""
        print("\n[SECURITY] Running security scans...")
        success = True

        # Python security scan
        if not self.run_command(["python", "-m", "safety", "check"]):
            success = False

        if not self.run_command(["python", "-m", "bandit", "-r", ".", "-x", "./venv,./node_modules,./FinRobot-master"]):
            success = False

        # JavaScript security scan
        webapp_dir = self.project_root / "webapp"
        if webapp_dir.exists():
            if not self.run_command(["npm", "audit"], cwd=webapp_dir, use_poetry=False):
                print("  Note: npm audit found vulnerabilities (check output above)")

        return success

    def format_all(self) -> bool:
        """Format all code."""
        print("[FORMAT] Formatting all code...")
        success = True

        if not self.format_python():
            success = False

        if not self.format_javascript():
            success = False

        return success

    def lint_all(self) -> bool:
        """Lint all code."""
        print("[LINT] Linting all code...")
        success = True

        if not self.lint_python():
            success = False

        if not self.lint_javascript():
            success = False

        if not self.type_check_javascript():
            success = False

        return success

    def test_all(self) -> bool:
        """Run all tests."""
        print("[TEST] Running all tests...")
        success = True

        if not self.run_python_tests():
            success = False

        if not self.run_javascript_tests():
            success = False

        return success

    def validate_all(self) -> bool:
        """Run complete validation pipeline."""
        print("[VALIDATE] Running complete validation pipeline...")
        success = True

        if not self.format_all():
            success = False

        if not self.lint_all():
            success = False

        if not self.test_all():
            success = False

        if not self.security_scan():
            success = False

        if success:
            print("\n[SUCCESS] All validation checks passed!")
        else:
            print("\n[FAILED] Some validation checks failed!")

        return success


def main():
    parser = argparse.ArgumentParser(description="NovaSignal Development Tools")
    parser.add_argument("command", nargs="?", default="validate", help="Command to run")
    parser.add_argument("--project-root", type=Path, help="Project root directory")

    args = parser.parse_args()

    dev_tools = DevTools(args.project_root)

    commands = {
        "format": dev_tools.format_all,
        "format-python": dev_tools.format_python,
        "format-js": dev_tools.format_javascript,
        "lint": dev_tools.lint_all,
        "lint-python": dev_tools.lint_python,
        "lint-js": dev_tools.lint_javascript,
        "test": dev_tools.test_all,
        "test-python": dev_tools.run_python_tests,
        "test-js": dev_tools.run_javascript_tests,
        "security": dev_tools.security_scan,
        "validate": dev_tools.validate_all,
        "type-check": dev_tools.type_check_javascript,
    }

    if args.command not in commands:
        print(f"Unknown command: {args.command}")
        print(f"Available commands: {', '.join(commands.keys())}")
        sys.exit(1)

    success = commands[args.command]()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
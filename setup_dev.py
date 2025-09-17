#!/usr/bin/env python3
"""
NovaSignal Desktop Development Environment Setup Script
=====================================================

This script automates the setup of a development environment for NovaSignal Desktop,
including dependency installation, security scanning setup, and development tools.
"""

import sys
import subprocess
import shutil
import os
from pathlib import Path
from typing import List, Dict, Optional
import platform


class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


class DevEnvironmentSetup:
    """Handles the setup of the NovaSignal Desktop development environment."""

    def __init__(self):
        self.python_min_version = (3, 8)
        self.required_tools = {
            'poetry': 'Poetry dependency manager',
            'git': 'Git version control',
        }
        self.optional_extras = [
            'trading',
            'ai-ml',
            'technical-analysis',
            'web',
            'dev',
            'security'
        ]

    def print_colored(self, message: str, color: str = Colors.OKGREEN):
        """Print colored message to terminal."""
        print(f"{color}{message}{Colors.ENDC}")

    def print_header(self, message: str):
        """Print section header."""
        self.print_colored(f"\n{'='*60}", Colors.HEADER)
        self.print_colored(f"{message}", Colors.HEADER)
        self.print_colored(f"{'='*60}", Colors.HEADER)

    def run_command(self, command: List[str], description: str,
                   check: bool = True, capture_output: bool = False) -> Optional[subprocess.CompletedProcess]:
        """Run a shell command with error handling."""
        try:
            self.print_colored(f"🔄 {description}...", Colors.OKBLUE)

            if capture_output:
                result = subprocess.run(command, capture_output=True, text=True, check=check)
            else:
                result = subprocess.run(command, check=check)

            self.print_colored(f"✅ {description} - SUCCESS", Colors.OKGREEN)
            return result

        except subprocess.CalledProcessError as e:
            self.print_colored(f"❌ {description} - FAILED", Colors.FAIL)
            if capture_output and e.stdout:
                print(f"STDOUT: {e.stdout}")
            if capture_output and e.stderr:
                print(f"STDERR: {e.stderr}")
            if check:
                raise
            return None
        except FileNotFoundError:
            self.print_colored(f"❌ {description} - COMMAND NOT FOUND", Colors.FAIL)
            if check:
                raise
            return None

    def check_python_version(self) -> bool:
        """Check if Python version meets minimum requirements."""
        current_version = sys.version_info[:2]

        if current_version >= self.python_min_version:
            self.print_colored(
                f"✅ Python {'.'.join(map(str, current_version))} meets minimum requirement "
                f"({'.'.join(map(str, self.python_min_version))})",
                Colors.OKGREEN
            )
            return True
        else:
            self.print_colored(
                f"❌ Python {'.'.join(map(str, current_version))} is below minimum requirement "
                f"({'.'.join(map(str, self.python_min_version))})",
                Colors.FAIL
            )
            return False

    def check_required_tools(self) -> Dict[str, bool]:
        """Check if required tools are available."""
        results = {}

        for tool, description in self.required_tools.items():
            if shutil.which(tool):
                self.print_colored(f"✅ {tool}: {description} - FOUND", Colors.OKGREEN)
                results[tool] = True
            else:
                self.print_colored(f"❌ {tool}: {description} - NOT FOUND", Colors.FAIL)
                results[tool] = False

        return results

    def install_poetry(self) -> bool:
        """Install Poetry if not present."""
        if shutil.which('poetry'):
            self.print_colored("✅ Poetry already installed", Colors.OKGREEN)
            return True

        try:
            self.print_colored("📦 Installing Poetry...", Colors.OKBLUE)

            # Use pip to install Poetry (simpler approach)
            self.run_command([sys.executable, '-m', 'pip', 'install', 'poetry>=1.7.0'],
                           "Installing Poetry via pip")

            # Verify installation
            result = self.run_command(['poetry', '--version'],
                                    "Verifying Poetry installation",
                                    capture_output=True)

            if result:
                self.print_colored(f"✅ Poetry installed: {result.stdout.strip()}", Colors.OKGREEN)
                return True

        except Exception as e:
            self.print_colored(f"❌ Failed to install Poetry: {e}", Colors.FAIL)
            return False

        return False

    def configure_poetry(self) -> bool:
        """Configure Poetry settings."""
        try:
            # Configure Poetry to create venv in project directory
            self.run_command(['poetry', 'config', 'virtualenvs.in-project', 'true'],
                           "Configuring Poetry to use project-level virtual environments")

            self.run_command(['poetry', 'config', 'virtualenvs.prefer-active-python', 'true'],
                           "Configuring Poetry to prefer active Python version")

            return True

        except Exception as e:
            self.print_colored(f"❌ Failed to configure Poetry: {e}", Colors.FAIL)
            return False

    def check_pyproject_toml(self) -> bool:
        """Check if pyproject.toml exists."""
        pyproject_path = Path('pyproject.toml')

        if pyproject_path.exists():
            self.print_colored("✅ pyproject.toml found", Colors.OKGREEN)
            return True
        else:
            self.print_colored("❌ pyproject.toml not found in current directory", Colors.FAIL)
            self.print_colored("Make sure you're running this script from the project root", Colors.WARNING)
            return False

    def install_dependencies(self, extras: Optional[List[str]] = None) -> bool:
        """Install project dependencies using Poetry."""
        try:
            # First, just install basic dependencies
            self.run_command(['poetry', 'install'], "Installing base dependencies")

            # Install with extras if specified
            if extras:
                extras_str = ' '.join(extras)
                self.run_command(['poetry', 'install', '--extras', extras_str],
                               f"Installing extra dependencies: {extras_str}")

            return True

        except Exception as e:
            self.print_colored(f"❌ Failed to install dependencies: {e}", Colors.FAIL)
            return False

    def setup_pre_commit(self) -> bool:
        """Set up pre-commit hooks."""
        try:
            # Check if pre-commit config exists
            if not Path('.pre-commit-config.yaml').exists():
                self.print_colored("⚠️  .pre-commit-config.yaml not found, skipping pre-commit setup",
                                 Colors.WARNING)
                return True

            # Install pre-commit hooks
            self.run_command(['poetry', 'run', 'pre-commit', 'install'],
                           "Installing pre-commit hooks")

            return True

        except Exception as e:
            self.print_colored(f"❌ Failed to setup pre-commit: {e}", Colors.FAIL)
            return False

    def run_security_scans(self) -> bool:
        """Run initial security scans."""
        success = True

        # Safety check
        try:
            self.run_command(['poetry', 'run', 'safety', 'check'],
                           "Running Safety vulnerability scan")
        except:
            self.print_colored("⚠️  Safety scan failed or not installed", Colors.WARNING)
            success = False

        # Bandit check
        try:
            self.run_command(['poetry', 'run', 'bandit', '-r', '.',
                            '-x', 'JUNK/,FinRobot-master/,tests/'],
                           "Running Bandit security scan")
        except:
            self.print_colored("⚠️  Bandit scan failed or not installed", Colors.WARNING)
            success = False

        # pip-audit check
        try:
            self.run_command(['poetry', 'run', 'pip-audit'],
                           "Running pip-audit vulnerability scan")
        except:
            self.print_colored("⚠️  pip-audit scan failed or not installed", Colors.WARNING)
            success = False

        return success

    def test_critical_imports(self) -> bool:
        """Test that critical packages can be imported."""
        critical_packages = {
            'fastapi': 'Web framework',
            'redis': 'Caching and message broker',
            'pandas': 'Data processing',
            'numpy': 'Numerical computing',
            'pydantic': 'Data validation',
        }

        success = True

        for package, description in critical_packages.items():
            try:
                result = self.run_command(['poetry', 'run', 'python', '-c', f'import {package}'],
                                        f"Testing import: {package} ({description})")
                if not result:
                    success = False
            except:
                self.print_colored(f"❌ Failed to import {package}: {description}", Colors.FAIL)
                success = False

        return success

    def create_activation_script(self):
        """Create script to activate the Poetry environment."""
        if platform.system() == 'Windows':
            script_name = 'activate_env.bat'
            script_content = '''@echo off
echo Activating NovaSignal Desktop development environment...
poetry shell
'''
        else:
            script_name = 'activate_env.sh'
            script_content = '''#!/bin/bash
echo "Activating NovaSignal Desktop development environment..."
poetry shell
'''

        with open(script_name, 'w') as f:
            f.write(script_content)

        if platform.system() != 'Windows':
            os.chmod(script_name, 0o755)

        self.print_colored(f"✅ Created environment activation script: {script_name}", Colors.OKGREEN)

    def setup(self, install_extras: bool = True, run_security: bool = True) -> bool:
        """Main setup method."""
        self.print_header("🚀 NovaSignal Desktop Development Environment Setup")

        # Check Python version
        if not self.check_python_version():
            return False

        # Check required tools
        tool_results = self.check_required_tools()

        # Install Poetry if needed
        if not tool_results.get('poetry', False):
            if not self.install_poetry():
                return False

        # Configure Poetry
        if not self.configure_poetry():
            return False

        # Check for pyproject.toml
        if not self.check_pyproject_toml():
            return False

        # Install dependencies
        extras = self.optional_extras if install_extras else None
        if not self.install_dependencies(extras):
            return False

        # Set up pre-commit hooks
        self.setup_pre_commit()

        # Run security scans
        if run_security:
            self.run_security_scans()

        # Test critical imports
        if not self.test_critical_imports():
            self.print_colored("⚠️  Some critical imports failed. Check logs above.", Colors.WARNING)

        # Create activation script
        self.create_activation_script()

        self.print_header("🎉 Setup Complete!")
        self.print_colored("To activate the environment, run:", Colors.OKBLUE)
        if platform.system() == 'Windows':
            self.print_colored("  activate_env.bat", Colors.BOLD)
        else:
            self.print_colored("  ./activate_env.sh", Colors.BOLD)
        self.print_colored("Or use: poetry shell", Colors.BOLD)

        self.print_colored("\nTo install additional packages:", Colors.OKBLUE)
        self.print_colored("  poetry add <package-name>", Colors.BOLD)

        self.print_colored("\nTo run commands in the environment:", Colors.OKBLUE)
        self.print_colored("  poetry run <command>", Colors.BOLD)

        return True


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Setup NovaSignal Desktop development environment')
    parser.add_argument('--no-extras', action='store_true',
                       help='Skip installation of optional extras')
    parser.add_argument('--no-security', action='store_true',
                       help='Skip security scans')

    args = parser.parse_args()

    setup = DevEnvironmentSetup()
    success = setup.setup(
        install_extras=not args.no_extras,
        run_security=not args.no_security
    )

    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()
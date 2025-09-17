# NovaSignal Desktop - Dependency Migration Plan

## Executive Summary

This document outlines a comprehensive strategy for migrating from scattered `requirements.txt` files to a centralized `pyproject.toml`-based dependency management system using Poetry. The migration prioritizes security, maintainability, and developer experience.

## Migration Strategy Overview

### Phase 1: Foundation Setup (Week 1)
**Objective**: Establish core infrastructure and resolve critical conflicts

#### Critical Issues Resolution
1. **Fix Invalid Torch Version**
   ```bash
   # Replace torch==2.8.0 with torch>=2.1.0,<2.2.0
   # This version doesn't exist and will break installations
   ```

2. **Standardize Redis Versions**
   ```bash
   # Consolidate to redis>=5.0.0,<6.0.0 across all components
   # Major version differences can cause runtime failures
   ```

3. **Resolve FastAPI Inconsistencies**
   ```bash
   # Standardize to fastapi>=0.104.1,<0.105.0
   # Ensure API compatibility across services
   ```

#### Tool Installation and Setup
```bash
# Install Poetry (recommended approach for 2025)
pip install poetry>=1.7.0

# Configure Poetry to use project-level venv
poetry config virtualenvs.in-project true
poetry config virtualenvs.prefer-active-python true
```

#### Security Scanning Implementation
```bash
# Install security scanning tools
pip install safety>=2.3.0 bandit>=1.7.0 pip-audit>=2.6.0

# Run initial security audit
safety check
bandit -r . -x JUNK/,FinRobot-master/
pip-audit
```

### Phase 2: Core Migration (Week 2)
**Objective**: Migrate core components to centralized dependency management

#### Step 1: Initialize Poetry Project
```bash
# Initialize with existing pyproject.toml
poetry install

# Verify installation
poetry env info
poetry show --tree
```

#### Step 2: Component-by-Component Migration
**Priority Order**:
1. **Backend Core Services** (highest priority)
   - `backend/supernova-bridge/`
   - `backend/nautilus/`
   - `backend/ml-predictor/`
   - `backend/realtime_streaming/`

2. **Web Components** (medium priority)
   - `supernova-web/backend/`
   - `nova_trader/`

3. **AI/ML Components** (medium priority)
   - Root level AI requirements

4. **Legacy Components** (lowest priority)
   - `JUNK/` folder components
   - `FinRobot-master/` (third-party)

#### Step 3: Install Core Dependencies
```bash
# Install base dependencies
poetry install

# Install specific feature groups
poetry install --extras "trading ai-ml technical-analysis"

# Install development dependencies
poetry install --with dev
```

### Phase 3: Environment Standardization (Week 3)
**Objective**: Create reproducible development environments

#### Development Environment Setup
```bash
# Create development setup script
cat > setup_dev.sh << 'EOF'
#!/bin/bash
set -e

echo "Setting up NovaSignal Desktop development environment..."

# Check Python version
python_version=$(python3 --version | grep -oE '[0-9]+\.[0-9]+')
if [[ $(echo "$python_version >= 3.8" | bc -l) -eq 0 ]]; then
    echo "Error: Python 3.8+ required. Current: $python_version"
    exit 1
fi

# Install Poetry if not present
if ! command -v poetry &> /dev/null; then
    echo "Installing Poetry..."
    pip install poetry>=1.7.0
fi

# Configure Poetry
poetry config virtualenvs.in-project true
poetry config virtualenvs.prefer-active-python true

# Install dependencies
echo "Installing dependencies..."
poetry install --extras "trading ai-ml technical-analysis web dev"

# Install pre-commit hooks
poetry run pre-commit install

# Run security scan
echo "Running security scans..."
poetry run safety check
poetry run bandit -r . -x JUNK/,FinRobot-master/

echo "Development environment setup complete!"
echo "Activate environment: poetry shell"
EOF

chmod +x setup_dev.sh
```

#### Lock File Generation
```bash
# Generate poetry.lock file
poetry lock

# Verify lock file
poetry check
poetry show --outdated
```

### Phase 4: CI/CD Integration (Week 4)
**Objective**: Automate dependency management and security scanning

#### GitHub Actions Workflow
```yaml
# .github/workflows/dependency-security.yml
name: Dependency Security Scan

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]
  schedule:
    - cron: '0 6 * * 1'  # Weekly on Monday

jobs:
  security-scan:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'

    - name: Install Poetry
      uses: snok/install-poetry@v1
      with:
        version: latest
        virtualenvs-create: true
        virtualenvs-in-project: true

    - name: Install dependencies
      run: poetry install --extras "dev security-scan"

    - name: Run Safety check
      run: poetry run safety check --json --output safety-report.json

    - name: Run Bandit security scan
      run: poetry run bandit -r . -x JUNK/,FinRobot-master/ -f json -o bandit-report.json

    - name: Run pip-audit
      run: poetry run pip-audit --format=json --output=pip-audit-report.json

    - name: Upload security reports
      uses: actions/upload-artifact@v3
      if: always()
      with:
        name: security-reports
        path: "*-report.json"

  dependency-update:
    runs-on: ubuntu-latest
    if: github.event_name == 'schedule'
    steps:
    - uses: actions/checkout@v4

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'

    - name: Install Poetry
      uses: snok/install-poetry@v1

    - name: Update dependencies
      run: |
        poetry update
        poetry export -f requirements.txt --output requirements.txt --without-hashes

    - name: Create Pull Request
      uses: peter-evans/create-pull-request@v5
      with:
        token: ${{ secrets.GITHUB_TOKEN }}
        commit-message: 'chore: update dependencies'
        title: 'Automated Dependency Update'
        body: 'Automated dependency update via GitHub Actions'
        branch: dependency-updates
```

#### Pre-commit Hooks Configuration
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: https://github.com/psf/black
    rev: 23.11.0
    hooks:
      - id: black
        exclude: ^(JUNK/|FinRobot-master/)

  - repo: https://github.com/charliermarsh/ruff-pre-commit
    rev: v0.1.7
    hooks:
      - id: ruff
        exclude: ^(JUNK/|FinRobot-master/)

  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.5
    hooks:
      - id: bandit
        exclude: ^(JUNK/|FinRobot-master/|tests/)

  - repo: local
    hooks:
      - id: safety
        name: safety
        entry: poetry run safety check
        language: system
        pass_filenames: false

      - id: pip-audit
        name: pip-audit
        entry: poetry run pip-audit
        language: system
        pass_filenames: false
```

## Component-Specific Migration Steps

### Backend Services Migration

#### 1. Supernova Bridge Service
```bash
cd backend/supernova-bridge/
# Backup existing requirements
cp requirements.txt requirements.txt.backup

# Install using Poetry extras
poetry install --extras "trading realtime security"

# Test service startup
poetry run python -m supernova_bridge
```

#### 2. Nautilus Trading Engine
```bash
cd backend/nautilus/
# Handle nautilus_trader[all] dependency
poetry install --extras "trading technical-analysis"

# Verify Nautilus functionality
poetry run python -c "import nautilus_trader; print('Nautilus OK')"
```

#### 3. ML Predictor Service
```bash
cd backend/ml-predictor/
# Install ML dependencies
poetry install --extras "ai-ml ml-training"

# Test PyTorch installation
poetry run python -c "import torch; print(f'PyTorch {torch.__version__} OK')"
```

### Web Components Migration

#### 1. Nova Trader Web Interface
```bash
cd nova_trader/
# Install web dependencies
poetry install --extras "web trading"

# Test FastAPI startup
poetry run uvicorn main:app --reload --port 8001
```

#### 2. SuperNova Web Backend
```bash
cd supernova-web/backend/
# Install web and payment dependencies
poetry install --extras "web security"

# Test Stripe integration
poetry run python -c "import stripe; print('Stripe OK')"
```

## Legacy Component Handling

### JUNK Folder Strategy
```bash
# Option 1: Isolate with separate virtual environment
cd JUNK/novavault/
python -m venv venv-legacy
source venv-legacy/bin/activate  # or venv-legacy\Scripts\activate on Windows
pip install -r requirements.txt

# Option 2: Create legacy extra in pyproject.toml
poetry install --extras "gui-legacy"
```

### FinRobot Integration
```bash
# Keep as git submodule with separate environment
cd FinRobot-master/
python -m venv venv-finrobot
source venv-finrobot/bin/activate
pip install -r requirements.txt

# Or integrate specific components into main project
poetry add pyautogen finnhub-python yfinance mplfinance
```

## Testing and Validation

### Automated Testing Suite
```bash
# Create comprehensive test script
cat > test_migration.py << 'EOF'
#!/usr/bin/env python3
"""
Test script to validate dependency migration success
"""
import sys
import importlib
import subprocess
from typing import List, Dict

CRITICAL_PACKAGES = {
    'fastapi': 'Web framework',
    'redis': 'Caching and message broker',
    'pandas': 'Data processing',
    'numpy': 'Numerical computing',
    'anthropic': 'AI services',
    'nautilus_trader': 'Trading engine',
    'torch': 'Machine learning',
}

def test_package_import(package_name: str, description: str) -> bool:
    """Test if a package can be imported successfully"""
    try:
        importlib.import_module(package_name)
        print(f"✅ {package_name}: {description} - OK")
        return True
    except ImportError as e:
        print(f"❌ {package_name}: {description} - FAILED ({e})")
        return False

def test_security_tools() -> bool:
    """Test security scanning tools"""
    tools = ['safety', 'bandit', 'pip-audit']
    results = []

    for tool in tools:
        try:
            result = subprocess.run([tool, '--version'],
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ {tool}: Security scanning tool - OK")
                results.append(True)
            else:
                print(f"❌ {tool}: Security scanning tool - FAILED")
                results.append(False)
        except FileNotFoundError:
            print(f"❌ {tool}: Security scanning tool - NOT FOUND")
            results.append(False)

    return all(results)

def main():
    print("🔍 Testing NovaSignal Desktop dependency migration...")
    print("=" * 60)

    # Test critical package imports
    import_results = []
    for package, description in CRITICAL_PACKAGES.items():
        result = test_package_import(package, description)
        import_results.append(result)

    print("\n🔒 Testing security tools...")
    security_result = test_security_tools()

    print("\n" + "=" * 60)
    if all(import_results) and security_result:
        print("🎉 All tests passed! Migration successful.")
        sys.exit(0)
    else:
        print("⚠️  Some tests failed. Check errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
EOF

# Run validation
poetry run python test_migration.py
```

### Service Startup Tests
```bash
# Test all services can start
cat > test_services.sh << 'EOF'
#!/bin/bash
set -e

echo "Testing service startup capabilities..."

# Test FastAPI services
echo "Testing FastAPI services..."
timeout 10s poetry run uvicorn backend.supernova_bridge.main:app --port 8001 &
sleep 5
kill %1 2>/dev/null || true

# Test ML predictor
echo "Testing ML predictor..."
timeout 10s poetry run python backend/ml_predictor/main.py &
sleep 5
kill %1 2>/dev/null || true

# Test Nautilus trader
echo "Testing Nautilus trader..."
poetry run python -c "from nautilus_trader.live.node import TradingNode; print('Nautilus import OK')"

echo "All service tests completed!"
EOF

chmod +x test_services.sh
./test_services.sh
```

## Rollback Strategy

### Emergency Rollback Plan
```bash
# Create rollback script
cat > rollback.sh << 'EOF'
#!/bin/bash
echo "Rolling back to requirements.txt based installation..."

# Deactivate Poetry environment
deactivate 2>/dev/null || true

# Restore backup requirements files
find . -name "requirements.txt.backup" -exec sh -c 'mv "$1" "${1%.backup}"' _ {} \;

# Create traditional virtual environment
python -m venv venv-rollback
source venv-rollback/bin/activate

# Install from requirements files
find . -name "requirements.txt" -not -path "./JUNK/*" -exec pip install -r {} \;

echo "Rollback complete. Activate environment: source venv-rollback/bin/activate"
EOF

chmod +x rollback.sh
```

## Success Metrics

### Key Performance Indicators
1. **Installation Time**: Target <5 minutes for full environment setup
2. **Dependency Conflicts**: Zero unresolved conflicts
3. **Security Vulnerabilities**: Zero high/critical vulnerabilities
4. **Service Startup Time**: All services start within 30 seconds
5. **Developer Onboarding**: New developers productive within 1 hour

### Monitoring and Alerts
```bash
# Weekly dependency health check
cat > weekly_health_check.sh << 'EOF'
#!/bin/bash
echo "Running weekly dependency health check..."

# Check for outdated packages
poetry show --outdated > outdated_packages.txt

# Run security scans
poetry run safety check --json > safety_report.json
poetry run bandit -r . -x JUNK/,FinRobot-master/ -f json > bandit_report.json

# Check for dependency conflicts
poetry check

echo "Health check complete. Review reports for issues."
EOF
```

## Timeline Summary

| Phase | Duration | Key Deliverables |
|-------|----------|------------------|
| Phase 1 | Week 1 | Foundation setup, critical fixes, security tools |
| Phase 2 | Week 2 | Core migration, Poetry setup, component migration |
| Phase 3 | Week 3 | Environment standardization, dev setup automation |
| Phase 4 | Week 4 | CI/CD integration, automated scanning |

## Post-Migration Benefits

1. **Security**: Automated vulnerability scanning and alerting
2. **Reproducibility**: Lock files ensure consistent environments
3. **Maintainability**: Single source of truth for dependencies
4. **Developer Experience**: One-command environment setup
5. **CI/CD**: Automated dependency updates and testing
6. **Performance**: Faster dependency resolution with modern tools

## Support and Training

### Developer Training Plan
1. **Poetry Basics**: 30-minute session on Poetry commands
2. **Security Tools**: Introduction to safety, bandit, pip-audit
3. **CI/CD Integration**: Understanding automated workflows
4. **Troubleshooting**: Common issues and resolution strategies

### Documentation Updates
1. Updated README with new setup instructions
2. Developer onboarding guide
3. Dependency management best practices
4. Security scanning procedures

This migration plan provides a structured approach to modernizing the NovaSignal Desktop dependency management while maintaining system stability and developer productivity.
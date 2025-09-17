#!/usr/bin/env python3
"""
NovaSignal Security Scanner
==========================

Automated security scanner for detecting vulnerabilities in the NovaSignal Desktop codebase.
Designed to be run as part of CI/CD pipeline and pre-commit hooks.

Scans for:
- Hardcoded secrets and API keys
- Weak password hashing implementations
- Insecure cryptographic practices
- Environment variable misconfigurations
- SQL injection vulnerabilities
- Path traversal vulnerabilities
- Unsafe deserialization
- Weak randomness
- Insecure file permissions

Usage:
    python security_scanner.py                    # Scan current directory
    python security_scanner.py /path/to/project   # Scan specific directory
    python security_scanner.py --fix              # Auto-fix issues where possible
"""

import os
import re
import json
import argparse
import hashlib
from pathlib import Path
from typing import Dict, List, Set, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import sys

@dataclass
class SecurityIssue:
    """Represents a security issue found during scanning"""
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    category: str  # secrets, crypto, injection, etc.
    description: str
    file_path: str
    line_number: int
    line_content: str
    recommendation: str
    cwe_id: Optional[str] = None  # Common Weakness Enumeration ID
    owasp_category: Optional[str] = None

class SecurityScanner:
    """Main security scanner class"""

    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.issues: List[SecurityIssue] = []
        self.stats = {
            "files_scanned": 0,
            "critical_issues": 0,
            "high_issues": 0,
            "medium_issues": 0,
            "low_issues": 0,
            "scan_time": 0
        }

        # File extensions to scan
        self.scan_extensions = {
            '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cs', '.cpp', '.c',
            '.php', '.rb', '.go', '.rs', '.scala', '.kotlin', '.swift', '.sql',
            '.env', '.config', '.conf', '.ini', '.yaml', '.yml', '.json', '.xml'
        }

        # Directories to exclude from scanning
        self.exclude_dirs = {
            '.git', '.venv', 'venv', 'node_modules', '__pycache__', '.pytest_cache',
            'dist', 'build', 'target', 'bin', 'obj', '.idea', '.vscode'
        }

        # Initialize vulnerability patterns
        self._init_vulnerability_patterns()

    def _init_vulnerability_patterns(self):
        """Initialize vulnerability detection patterns"""

        # Hardcoded secrets patterns
        self.secret_patterns = [
            # API Keys
            (r'(?i)(api[_-]?key|apikey|access[_-]?key)\s*[=:]\s*["\']([a-zA-Z0-9_\-]{20,})["\']', 'API Key'),
            (r'(?i)(secret[_-]?key|secretkey)\s*[=:]\s*["\']([a-zA-Z0-9_\-]{20,})["\']', 'Secret Key'),
            (r'(?i)(private[_-]?key|privatekey)\s*[=:]\s*["\']([a-zA-Z0-9_\-]{20,})["\']', 'Private Key'),

            # Specific service patterns
            (r'sk-[a-zA-Z0-9]{20,}', 'OpenAI API Key'),
            (r'sk-ant-[a-zA-Z0-9]{20,}', 'Anthropic API Key'),
            (r'hf_[a-zA-Z0-9]{34}', 'HuggingFace Token'),
            (r'ghp_[a-zA-Z0-9]{36}', 'GitHub Token'),
            (r'gho_[a-zA-Z0-9]{36}', 'GitHub OAuth Token'),
            (r'AIza[0-9A-Za-z\-_]{35}', 'Google API Key'),
            (r'AKIA[0-9A-Z]{16}', 'AWS Access Key'),
            (r'ya29\.[0-9A-Za-z\-_]+', 'Google OAuth Token'),

            # Generic patterns
            (r'(?i)(password|passwd|pwd)\s*[=:]\s*["\']([^"\']{8,})["\']', 'Hardcoded Password'),
            (r'(?i)(token)\s*[=:]\s*["\']([a-zA-Z0-9_\-]{20,})["\']', 'Access Token'),
            (r'(?i)(jwt[_-]?secret|jwtsecret)\s*[=:]\s*["\']([^"\']{10,})["\']', 'JWT Secret'),

            # Database connection strings
            (r'(?i)(database[_-]?url|db[_-]?url|connection[_-]?string)\s*[=:]\s*["\']([^"\']+://[^"\']+)["\']', 'Database URL'),

            # Weak defaults
            (r'(?i)["\']your[-_]?secret[-_]?key[-_]?here["\']', 'Default Secret'),
            (r'(?i)["\']changeme["\']', 'Default Password'),
            (r'(?i)["\']replace[-_]?with["\']', 'Placeholder Secret'),
        ]

        # Cryptographic vulnerability patterns
        self.crypto_patterns = [
            # Weak hashing
            (r'hashlib\.(md5|sha1)\(', 'Weak Hash Algorithm (MD5/SHA1)'),
            (r'\.encode\(\)\.hexdigest\(\)', 'Potential Weak Password Hashing'),
            (r'sha256\([^)]+\)\.hexdigest\(\)', 'SHA256 Password Hashing (Use Argon2/bcrypt)'),

            # Weak encryption
            (r'DES|3DES|RC4|RC2', 'Weak Encryption Algorithm'),
            (r'cipher\s*=\s*AES\.new\([^,]+,\s*AES\.MODE_ECB', 'AES ECB Mode (Insecure)'),

            # Weak randomness
            (r'random\.randint|random\.choice|random\.random', 'Weak Random Number Generation'),
            (r'Math\.random\(\)', 'Weak Random Number Generation (JS)'),

            # Hardcoded crypto keys/IVs
            (r'(?i)(key|iv)\s*=\s*["\'][0-9a-fA-F]{16,}["\']', 'Hardcoded Cryptographic Material'),
        ]

        # Injection vulnerability patterns
        self.injection_patterns = [
            # SQL Injection
            (r'execute\(["\'][^"\']*\+[^"\']*["\']', 'SQL Injection Risk'),
            (r'query\(["\'][^"\']*%s[^"\']*["\']', 'SQL Injection Risk'),
            (r'sql\s*=\s*["\'][^"\']*\+', 'SQL Injection Risk'),

            # Command Injection
            (r'os\.system\(["\'][^"\']*\+', 'Command Injection Risk'),
            (r'subprocess\.(call|run|Popen)\(["\'][^"\']*\+', 'Command Injection Risk'),
            (r'eval\(', 'Code Injection Risk'),
            (r'exec\(', 'Code Injection Risk'),

            # Path Traversal
            (r'open\(["\'][^"\']*\+[^"\']*["\']', 'Path Traversal Risk'),
            (r'os\.path\.join\([^)]*input', 'Path Traversal Risk'),

            # LDAP Injection
            (r'ldap[^)]*\(["\'][^"\']*\+', 'LDAP Injection Risk'),

            # XPath Injection
            (r'xpath[^)]*\(["\'][^"\']*\+', 'XPath Injection Risk'),
        ]

        # Configuration and environment patterns
        self.config_patterns = [
            # Debug mode in production
            (r'(?i)debug\s*=\s*true', 'Debug Mode Enabled'),
            (r'(?i)development.*true', 'Development Mode Enabled'),

            # Insecure SSL/TLS
            (r'(?i)ssl[_-]?verify\s*=\s*false', 'SSL Verification Disabled'),
            (r'(?i)verify[_-]?ssl\s*=\s*false', 'SSL Verification Disabled'),
            (r'(?i)insecure[_-]?skip[_-]?verify', 'TLS Verification Disabled'),

            # CORS misconfigurations
            (r'(?i)allow[_-]?origins?\s*=\s*\[?\s*["\']?\*["\']?\s*\]?', 'Permissive CORS Configuration'),

            # Weak session configuration
            (r'(?i)session[_-]?timeout\s*=\s*[0-9]+[0-9]{4,}', 'Very Long Session Timeout'),
            (r'(?i)remember[_-]?me.*true', 'Remember Me Feature'),
        ]

    def scan_project(self, fix_issues: bool = False) -> Dict[str, Any]:
        """Scan the entire project for security vulnerabilities"""
        start_time = datetime.now()
        print(f"[SCAN] Starting security scan of {self.project_root}")

        # Scan all files
        for file_path in self._get_files_to_scan():
            self._scan_file(file_path, fix_issues)
            self.stats["files_scanned"] += 1

        # Calculate stats
        for issue in self.issues:
            if issue.severity == "CRITICAL":
                self.stats["critical_issues"] += 1
            elif issue.severity == "HIGH":
                self.stats["high_issues"] += 1
            elif issue.severity == "MEDIUM":
                self.stats["medium_issues"] += 1
            else:
                self.stats["low_issues"] += 1

        self.stats["scan_time"] = (datetime.now() - start_time).total_seconds()

        return self._generate_report()

    def _get_files_to_scan(self) -> List[Path]:
        """Get list of files to scan"""
        files_to_scan = []

        for root, dirs, files in os.walk(self.project_root):
            # Remove excluded directories
            dirs[:] = [d for d in dirs if d not in self.exclude_dirs]

            for file in files:
                file_path = Path(root) / file
                if file_path.suffix.lower() in self.scan_extensions:
                    files_to_scan.append(file_path)

        return files_to_scan

    def _scan_file(self, file_path: Path, fix_issues: bool = False):
        """Scan a single file for vulnerabilities"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                lines = content.split('\n')

            # Scan for different types of vulnerabilities
            self._scan_for_secrets(file_path, lines)
            self._scan_for_crypto_issues(file_path, lines)
            self._scan_for_injection_vulnerabilities(file_path, lines)
            self._scan_for_config_issues(file_path, lines)

            # Special scans for specific file types
            if file_path.suffix == '.py':
                self._scan_python_specific(file_path, lines)
            elif file_path.suffix in ['.js', '.ts', '.jsx', '.tsx']:
                self._scan_javascript_specific(file_path, lines)

        except Exception as e:
            print(f"[WARNING] Error scanning {file_path}: {e}")

    def _scan_for_secrets(self, file_path: Path, lines: List[str]):
        """Scan for hardcoded secrets"""
        for line_num, line in enumerate(lines, 1):
            for pattern, secret_type in self.secret_patterns:
                matches = re.finditer(pattern, line)
                for match in matches:
                    # Skip obvious false positives
                    if self._is_false_positive_secret(line, match.group()):
                        continue

                    severity = "CRITICAL" if any(x in secret_type.lower() for x in ['api', 'secret', 'private', 'token']) else "HIGH"

                    self.issues.append(SecurityIssue(
                        severity=severity,
                        category="hardcoded_secrets",
                        description=f"Hardcoded {secret_type} detected",
                        file_path=str(file_path),
                        line_number=line_num,
                        line_content=line.strip(),
                        recommendation=f"Move {secret_type} to environment variables or secure secret management",
                        cwe_id="CWE-798",
                        owasp_category="A02:2021 – Cryptographic Failures"
                    ))

    def _scan_for_crypto_issues(self, file_path: Path, lines: List[str]):
        """Scan for cryptographic vulnerabilities"""
        for line_num, line in enumerate(lines, 1):
            for pattern, issue_type in self.crypto_patterns:
                if re.search(pattern, line):
                    severity = "HIGH" if "weak" in issue_type.lower() else "MEDIUM"

                    recommendation = "Use strong cryptographic algorithms: Argon2 for passwords, AES-256-GCM for encryption"
                    if "random" in issue_type.lower():
                        recommendation = "Use cryptographically secure random number generation (secrets module in Python)"

                    self.issues.append(SecurityIssue(
                        severity=severity,
                        category="cryptographic_weaknesses",
                        description=issue_type,
                        file_path=str(file_path),
                        line_number=line_num,
                        line_content=line.strip(),
                        recommendation=recommendation,
                        cwe_id="CWE-327",
                        owasp_category="A02:2021 – Cryptographic Failures"
                    ))

    def _scan_for_injection_vulnerabilities(self, file_path: Path, lines: List[str]):
        """Scan for injection vulnerabilities"""
        for line_num, line in enumerate(lines, 1):
            for pattern, issue_type in self.injection_patterns:
                if re.search(pattern, line):
                    severity = "HIGH" if "injection" in issue_type.lower() else "MEDIUM"

                    recommendation = "Use parameterized queries and input validation"
                    if "command" in issue_type.lower():
                        recommendation = "Avoid dynamic command construction, use subprocess with argument lists"
                    elif "sql" in issue_type.lower():
                        recommendation = "Use parameterized queries or ORM with proper escaping"

                    self.issues.append(SecurityIssue(
                        severity=severity,
                        category="injection_vulnerabilities",
                        description=issue_type,
                        file_path=str(file_path),
                        line_number=line_num,
                        line_content=line.strip(),
                        recommendation=recommendation,
                        cwe_id="CWE-89" if "sql" in issue_type.lower() else "CWE-78",
                        owasp_category="A03:2021 – Injection"
                    ))

    def _scan_for_config_issues(self, file_path: Path, lines: List[str]):
        """Scan for configuration security issues"""
        for line_num, line in enumerate(lines, 1):
            for pattern, issue_type in self.config_patterns:
                if re.search(pattern, line):
                    severity = "MEDIUM" if "debug" in issue_type.lower() else "HIGH"

                    recommendation = "Disable debug mode and enable security features in production"
                    if "ssl" in issue_type.lower() or "tls" in issue_type.lower():
                        recommendation = "Enable SSL/TLS verification for all external connections"
                    elif "cors" in issue_type.lower():
                        recommendation = "Configure CORS with specific allowed origins"

                    self.issues.append(SecurityIssue(
                        severity=severity,
                        category="security_misconfiguration",
                        description=issue_type,
                        file_path=str(file_path),
                        line_number=line_num,
                        line_content=line.strip(),
                        recommendation=recommendation,
                        cwe_id="CWE-16",
                        owasp_category="A05:2021 – Security Misconfiguration"
                    ))

    def _scan_python_specific(self, file_path: Path, lines: List[str]):
        """Python-specific security scans"""
        for line_num, line in enumerate(lines, 1):
            # Insecure deserialization
            if re.search(r'pickle\.loads?\(|cPickle\.loads?\(', line):
                self.issues.append(SecurityIssue(
                    severity="HIGH",
                    category="insecure_deserialization",
                    description="Insecure pickle deserialization",
                    file_path=str(file_path),
                    line_number=line_num,
                    line_content=line.strip(),
                    recommendation="Use JSON or other safe serialization formats",
                    cwe_id="CWE-502",
                    owasp_category="A08:2021 – Software and Data Integrity Failures"
                ))

            # Use of assert for security checks
            if re.search(r'assert\s+[^,]*auth|assert\s+[^,]*permission', line):
                self.issues.append(SecurityIssue(
                    severity="MEDIUM",
                    category="improper_authentication",
                    description="Assert used for security check",
                    file_path=str(file_path),
                    line_number=line_num,
                    line_content=line.strip(),
                    recommendation="Use proper exception handling instead of assert for security checks",
                    cwe_id="CWE-670",
                    owasp_category="A07:2021 – Identification and Authentication Failures"
                ))

    def _scan_javascript_specific(self, file_path: Path, lines: List[str]):
        """JavaScript/TypeScript-specific security scans"""
        for line_num, line in enumerate(lines, 1):
            # eval() usage
            if re.search(r'\beval\s*\(', line):
                self.issues.append(SecurityIssue(
                    severity="HIGH",
                    category="code_injection",
                    description="Use of eval() function",
                    file_path=str(file_path),
                    line_number=line_num,
                    line_content=line.strip(),
                    recommendation="Avoid eval(), use JSON.parse() for data or safer alternatives",
                    cwe_id="CWE-95",
                    owasp_category="A03:2021 – Injection"
                ))

            # innerHTML with concatenation
            if re.search(r'innerHTML\s*[+=]\s*[^;]*\+', line):
                self.issues.append(SecurityIssue(
                    severity="MEDIUM",
                    category="xss_vulnerability",
                    description="Potential XSS through innerHTML",
                    file_path=str(file_path),
                    line_number=line_num,
                    line_content=line.strip(),
                    recommendation="Use textContent or properly sanitize content before setting innerHTML",
                    cwe_id="CWE-79",
                    owasp_category="A03:2021 – Injection"
                ))

    def _is_false_positive_secret(self, line: str, match: str) -> bool:
        """Check if a secret match is likely a false positive"""
        false_positive_indicators = [
            'example', 'test', 'demo', 'placeholder', 'xxx', 'yyy',
            'replace', 'changeme', 'your_', 'dummy', 'fake',
            '123456', 'abcdef', 'sample'
        ]

        line_lower = line.lower()
        match_lower = match.lower()

        return any(indicator in line_lower or indicator in match_lower
                  for indicator in false_positive_indicators)

    def _generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive security report"""
        report = {
            "scan_metadata": {
                "timestamp": datetime.now().isoformat(),
                "project_root": str(self.project_root),
                "scanner_version": "1.0.0",
                "stats": self.stats
            },
            "summary": {
                "total_issues": len(self.issues),
                "critical_issues": self.stats["critical_issues"],
                "high_issues": self.stats["high_issues"],
                "medium_issues": self.stats["medium_issues"],
                "low_issues": self.stats["low_issues"],
                "security_score": self._calculate_security_score()
            },
            "issues_by_category": self._group_issues_by_category(),
            "issues_by_severity": self._group_issues_by_severity(),
            "detailed_issues": [self._issue_to_dict(issue) for issue in self.issues],
            "recommendations": self._generate_recommendations()
        }

        return report

    def _calculate_security_score(self) -> int:
        """Calculate security score (0-100)"""
        if not self.issues:
            return 100

        # Weight different severities
        score_impact = (
            self.stats["critical_issues"] * 25 +
            self.stats["high_issues"] * 15 +
            self.stats["medium_issues"] * 10 +
            self.stats["low_issues"] * 5
        )

        # Calculate score based on files scanned
        if self.stats["files_scanned"] == 0:
            return 100

        base_score = 100 - min(score_impact, 100)
        return max(0, base_score)

    def _group_issues_by_category(self) -> Dict[str, List[Dict]]:
        """Group issues by category"""
        categories = {}
        for issue in self.issues:
            if issue.category not in categories:
                categories[issue.category] = []
            categories[issue.category].append(self._issue_to_dict(issue))
        return categories

    def _group_issues_by_severity(self) -> Dict[str, List[Dict]]:
        """Group issues by severity"""
        severities = {"CRITICAL": [], "HIGH": [], "MEDIUM": [], "LOW": []}
        for issue in self.issues:
            severities[issue.severity].append(self._issue_to_dict(issue))
        return severities

    def _issue_to_dict(self, issue: SecurityIssue) -> Dict:
        """Convert SecurityIssue to dictionary"""
        return {
            "severity": issue.severity,
            "category": issue.category,
            "description": issue.description,
            "file_path": issue.file_path,
            "line_number": issue.line_number,
            "line_content": issue.line_content,
            "recommendation": issue.recommendation,
            "cwe_id": issue.cwe_id,
            "owasp_category": issue.owasp_category
        }

    def _generate_recommendations(self) -> List[str]:
        """Generate high-level security recommendations"""
        recommendations = []

        if self.stats["critical_issues"] > 0:
            recommendations.append("[CRITICAL] Address hardcoded secrets immediately - move to environment variables")

        if self.stats["high_issues"] > 0:
            recommendations.append("[HIGH] Review cryptographic implementations and injection vulnerabilities")

        categories = self._group_issues_by_category()

        if "hardcoded_secrets" in categories:
            recommendations.append("Implement proper secret management using environment variables or secret stores")

        if "cryptographic_weaknesses" in categories:
            recommendations.append("Upgrade to secure cryptographic algorithms (Argon2, AES-256-GCM)")

        if "injection_vulnerabilities" in categories:
            recommendations.append("Implement input validation and parameterized queries")

        if "security_misconfiguration" in categories:
            recommendations.append("Review and harden security configurations")

        # General recommendations
        recommendations.extend([
            "Implement security code review processes",
            "Run security scans regularly in CI/CD pipeline",
            "Train developers on secure coding practices",
            "Set up automated dependency vulnerability scanning"
        ])

        return recommendations

    def print_report(self, report: Dict[str, Any], verbose: bool = False):
        """Print formatted security report"""
        print("\n" + "="*80)
        print("NOVASIGNAL SECURITY SCAN REPORT")
        print("="*80)

        # Summary
        summary = report["summary"]
        score = summary["security_score"]
        print(f"\nSECURITY SCORE: {score}/100", end="")

        if score >= 90:
            print(" EXCELLENT")
        elif score >= 80:
            print(" GOOD")
        elif score >= 60:
            print(" NEEDS IMPROVEMENT")
        else:
            print(" CRITICAL - IMMEDIATE ACTION REQUIRED")

        print(f"\nSCAN STATISTICS:")
        print(f"   Files Scanned: {self.stats['files_scanned']}")
        print(f"   Scan Time: {self.stats['scan_time']:.2f} seconds")
        print(f"   Total Issues: {summary['total_issues']}")

        # Issue breakdown
        if summary["total_issues"] > 0:
            print(f"\nISSUES BY SEVERITY:")
            if summary["critical_issues"] > 0:
                print(f"   CRITICAL: {summary['critical_issues']}")
            if summary["high_issues"] > 0:
                print(f"   HIGH: {summary['high_issues']}")
            if summary["medium_issues"] > 0:
                print(f"   MEDIUM: {summary['medium_issues']}")
            if summary["low_issues"] > 0:
                print(f"   LOW: {summary['low_issues']}")

            # Show critical and high issues
            critical_high_issues = [issue for issue in self.issues
                                  if issue.severity in ["CRITICAL", "HIGH"]]

            if critical_high_issues:
                print(f"\nCRITICAL & HIGH SEVERITY ISSUES:")
                for i, issue in enumerate(critical_high_issues[:10], 1):  # Show top 10
                    severity_icon = "[CRITICAL]" if issue.severity == "CRITICAL" else "[HIGH]"
                    print(f"\n{i}. {severity_icon} {issue.description}")
                    print(f"   File: {issue.file_path}:{issue.line_number}")
                    print(f"   Fix: {issue.recommendation}")

                if len(critical_high_issues) > 10:
                    print(f"\n... and {len(critical_high_issues) - 10} more critical/high issues")

        # Recommendations
        print(f"\nRECOMMENDATIONS:")
        for rec in report["recommendations"][:5]:  # Show top 5
            print(f"   {rec}")

        print(f"\nFull report saved to: security_scan_report.json")
        print("="*80 + "\n")

def main():
    """Main function for CLI usage"""
    parser = argparse.ArgumentParser(description="NovaSignal Security Scanner")
    parser.add_argument("path", nargs="?", default=".",
                       help="Path to scan (default: current directory)")
    parser.add_argument("--fix", action="store_true",
                       help="Auto-fix issues where possible")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Verbose output")
    parser.add_argument("--output", "-o", default="security_scan_report.json",
                       help="Output file for detailed report")
    parser.add_argument("--fail-on", choices=["critical", "high", "medium", "low"],
                       default="high", help="Fail with exit code 1 if issues of this severity or higher are found")

    args = parser.parse_args()

    # Initialize and run scanner
    scanner = SecurityScanner(args.path)
    report = scanner.scan_project(fix_issues=args.fix)

    # Print report
    scanner.print_report(report, verbose=args.verbose)

    # Save detailed report
    with open(args.output, 'w') as f:
        json.dump(report, f, indent=2)

    # Exit with appropriate code for CI/CD
    severity_levels = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    fail_level = severity_levels[args.fail_on]

    has_failing_issues = (
        (fail_level <= 0 and report["summary"]["critical_issues"] > 0) or
        (fail_level <= 1 and report["summary"]["high_issues"] > 0) or
        (fail_level <= 2 and report["summary"]["medium_issues"] > 0) or
        (fail_level <= 3 and report["summary"]["low_issues"] > 0)
    )

    if has_failing_issues:
        print(f"[FAIL] Scan failed: Found {args.fail_on} or higher severity issues")
        sys.exit(1)
    else:
        print("[PASS] Security scan passed!")
        sys.exit(0)

if __name__ == "__main__":
    main()
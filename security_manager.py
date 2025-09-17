"""
NovaSignal Security Manager
==========================

Centralized security management for the NovaSignal Desktop application.
Handles encryption, hashing, secret management, and security utilities.

Security Features:
- Argon2 password hashing (OWASP recommended)
- AES-256-GCM encryption for sensitive data
- Secure random key generation
- Environment variable validation
- Secret rotation capabilities
- Security audit logging
"""

import os
import secrets
import hashlib
import base64
import logging
from typing import Dict, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
from pathlib import Path
import json

# Cryptography imports
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.fernet import Fernet
from cryptography.hazmat.backends import default_backend

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SecurityError(Exception):
    """Custom exception for security-related errors"""
    pass

class NovaSignalSecurityManager:
    """
    Centralized security manager for NovaSignal Desktop application
    """

    def __init__(self, config_path: Optional[str] = None):
        """Initialize security manager with configuration"""
        self.config_path = config_path or ".env"
        self.master_key = None
        self.encryption_key = None

        # Security configuration
        self.security_config = {
            "password_hash_algorithm": "argon2id",
            "encryption_algorithm": "AES-256-GCM",
            "key_derivation_iterations": 100000,
            "salt_length": 32,
            "iv_length": 12,
            "tag_length": 16,
            "min_password_length": 12,
            "password_complexity_required": True,
            "session_timeout_minutes": 60,
            "max_login_attempts": 5,
            "lockout_duration_minutes": 30
        }

        # Initialize audit log
        self.audit_log_path = "security_audit.log"
        self._setup_audit_logging()

        logger.info("NovaSignal Security Manager initialized")

    def _setup_audit_logging(self):
        """Setup security audit logging"""
        audit_handler = logging.FileHandler(self.audit_log_path)
        audit_formatter = logging.Formatter(
            '%(asctime)s - SECURITY - %(levelname)s - %(message)s'
        )
        audit_handler.setFormatter(audit_formatter)

        self.audit_logger = logging.getLogger('security_audit')
        self.audit_logger.addHandler(audit_handler)
        self.audit_logger.setLevel(logging.INFO)

    def audit_log(self, event: str, details: Dict[str, Any], level: str = "INFO"):
        """Log security events for audit purposes"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event": event,
            "details": details,
            "level": level
        }

        if level == "CRITICAL":
            self.audit_logger.critical(json.dumps(log_entry))
        elif level == "ERROR":
            self.audit_logger.error(json.dumps(log_entry))
        elif level == "WARNING":
            self.audit_logger.warning(json.dumps(log_entry))
        else:
            self.audit_logger.info(json.dumps(log_entry))

    # =================================================================
    # PASSWORD HASHING (SECURE IMPLEMENTATION)
    # =================================================================

    def hash_password(self, password: str, salt: Optional[bytes] = None) -> Tuple[str, bytes]:
        """
        Hash password using Argon2id (OWASP recommended)

        Args:
            password: Plain text password
            salt: Optional salt (will generate if not provided)

        Returns:
            Tuple of (hashed_password, salt)
        """
        if not self.validate_password_strength(password):
            raise SecurityError("Password does not meet security requirements")

        if salt is None:
            salt = os.urandom(self.security_config["salt_length"])

        # Use Argon2id with recommended parameters
        kdf = Argon2id(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=3,  # Argon2 iterations (time cost)
            memory=65536,  # Memory cost in KB (64MB)
            parallelism=4  # Thread count
        )

        password_bytes = password.encode('utf-8')
        hashed = kdf.derive(password_bytes)

        # Encode hash and salt for storage
        encoded_hash = base64.b64encode(hashed).decode('utf-8')

        self.audit_log("password_hashed", {
            "algorithm": "argon2id",
            "salt_length": len(salt),
            "hash_length": len(hashed)
        })

        return encoded_hash, salt

    def verify_password(self, password: str, hashed_password: str, salt: bytes) -> bool:
        """
        Verify password against Argon2id hash

        Args:
            password: Plain text password to verify
            hashed_password: Base64 encoded hash
            salt: Salt used for hashing

        Returns:
            True if password matches, False otherwise
        """
        try:
            kdf = Argon2id(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=3,
                memory=65536,
                parallelism=4
            )

            password_bytes = password.encode('utf-8')
            stored_hash = base64.b64decode(hashed_password.encode('utf-8'))

            # Verify will raise exception if password doesn't match
            kdf.verify(password_bytes, stored_hash)

            self.audit_log("password_verified", {"result": "success"})
            return True

        except Exception as e:
            self.audit_log("password_verified", {
                "result": "failure",
                "error": str(e)
            }, level="WARNING")
            return False

    def migrate_legacy_password(self, legacy_hash: str, new_password: str) -> Tuple[str, bytes]:
        """
        Migrate from legacy SHA256 hash to secure Argon2id

        Args:
            legacy_hash: Old SHA256 hash
            new_password: User's actual password (for rehashing)

        Returns:
            New hash and salt
        """
        # Verify the legacy hash first (if possible)
        legacy_computed = hashlib.sha256(new_password.encode()).hexdigest()

        if legacy_computed != legacy_hash:
            raise SecurityError("Legacy password verification failed")

        # Create new secure hash
        new_hash, salt = self.hash_password(new_password)

        self.audit_log("password_migrated", {
            "from_algorithm": "sha256",
            "to_algorithm": "argon2id",
            "migration_successful": True
        })

        return new_hash, salt

    def validate_password_strength(self, password: str) -> bool:
        """
        Validate password meets security requirements

        Args:
            password: Password to validate

        Returns:
            True if password meets requirements
        """
        if len(password) < self.security_config["min_password_length"]:
            return False

        if not self.security_config["password_complexity_required"]:
            return True

        # Check complexity requirements
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)

        return has_upper and has_lower and has_digit and has_special

    # =================================================================
    # ENCRYPTION AND DECRYPTION
    # =================================================================

    def generate_encryption_key(self) -> bytes:
        """Generate a secure 256-bit encryption key"""
        key = AESGCM.generate_key(bit_length=256)

        self.audit_log("encryption_key_generated", {
            "key_length_bits": 256,
            "algorithm": "AES-256-GCM"
        })

        return key

    def encrypt_data(self, data: Union[str, bytes], key: Optional[bytes] = None) -> Dict[str, str]:
        """
        Encrypt data using AES-256-GCM

        Args:
            data: Data to encrypt
            key: Encryption key (will generate if not provided)

        Returns:
            Dictionary with encrypted data, IV, and metadata
        """
        if key is None:
            key = self.generate_encryption_key()

        if isinstance(data, str):
            data = data.encode('utf-8')

        # Generate random IV
        iv = os.urandom(self.security_config["iv_length"])

        # Create cipher and encrypt
        cipher = AESGCM(key)
        ciphertext = cipher.encrypt(iv, data, None)

        # Return encrypted package
        encrypted_package = {
            "ciphertext": base64.b64encode(ciphertext).decode('utf-8'),
            "iv": base64.b64encode(iv).decode('utf-8'),
            "algorithm": "AES-256-GCM",
            "timestamp": datetime.now().isoformat()
        }

        self.audit_log("data_encrypted", {
            "algorithm": "AES-256-GCM",
            "data_length": len(data),
            "iv_length": len(iv)
        })

        return encrypted_package

    def decrypt_data(self, encrypted_package: Dict[str, str], key: bytes) -> bytes:
        """
        Decrypt data using AES-256-GCM

        Args:
            encrypted_package: Package from encrypt_data()
            key: Decryption key

        Returns:
            Decrypted data as bytes
        """
        try:
            ciphertext = base64.b64decode(encrypted_package["ciphertext"])
            iv = base64.b64decode(encrypted_package["iv"])

            cipher = AESGCM(key)
            plaintext = cipher.decrypt(iv, ciphertext, None)

            self.audit_log("data_decrypted", {
                "algorithm": encrypted_package.get("algorithm", "AES-256-GCM"),
                "success": True
            })

            return plaintext

        except Exception as e:
            self.audit_log("data_decrypted", {
                "success": False,
                "error": str(e)
            }, level="ERROR")
            raise SecurityError(f"Decryption failed: {str(e)}")

    # =================================================================
    # SECRET MANAGEMENT
    # =================================================================

    def generate_secure_secret(self, length: int = 32) -> str:
        """
        Generate cryptographically secure random secret

        Args:
            length: Length of secret in bytes

        Returns:
            URL-safe base64 encoded secret
        """
        secret = secrets.token_urlsafe(length)

        self.audit_log("secret_generated", {
            "length_bytes": length,
            "output_length": len(secret)
        })

        return secret

    def generate_api_key(self, prefix: str = "nsk", length: int = 32) -> str:
        """
        Generate API key with prefix

        Args:
            prefix: API key prefix
            length: Random part length

        Returns:
            Formatted API key
        """
        random_part = secrets.token_urlsafe(length)
        api_key = f"{prefix}_{random_part}"

        self.audit_log("api_key_generated", {
            "prefix": prefix,
            "length": length
        })

        return api_key

    def validate_api_key_format(self, api_key: str, expected_prefix: str = None) -> bool:
        """
        Validate API key format

        Args:
            api_key: API key to validate
            expected_prefix: Expected prefix (optional)

        Returns:
            True if format is valid
        """
        if not api_key or len(api_key) < 10:
            return False

        if expected_prefix and not api_key.startswith(f"{expected_prefix}_"):
            return False

        # Check for valid base64 characters after prefix
        if "_" in api_key:
            parts = api_key.split("_", 1)
            if len(parts) == 2:
                try:
                    base64.urlsafe_b64decode(parts[1] + "===")  # Add padding
                    return True
                except:
                    pass

        return False

    def rotate_secret(self, old_secret: str) -> str:
        """
        Generate new secret for rotation

        Args:
            old_secret: Current secret

        Returns:
            New secret
        """
        # Generate new secret with same length as old one
        old_length = len(base64.urlsafe_b64decode(old_secret + "==="))
        new_secret = self.generate_secure_secret(old_length)

        self.audit_log("secret_rotated", {
            "old_secret_length": len(old_secret),
            "new_secret_length": len(new_secret)
        })

        return new_secret

    # =================================================================
    # ENVIRONMENT VALIDATION
    # =================================================================

    def validate_environment_security(self, env_path: str = ".env") -> Dict[str, Any]:
        """
        Validate environment configuration for security issues

        Args:
            env_path: Path to environment file

        Returns:
            Validation report
        """
        report = {
            "file_exists": False,
            "file_readable": False,
            "security_issues": [],
            "recommendations": [],
            "secrets_found": [],
            "weak_secrets": [],
            "score": 0
        }

        if not os.path.exists(env_path):
            report["recommendations"].append(f"Environment file {env_path} not found")
            return report

        report["file_exists"] = True

        try:
            with open(env_path, 'r') as f:
                content = f.read()
            report["file_readable"] = True
        except Exception as e:
            report["security_issues"].append(f"Cannot read environment file: {e}")
            return report

        # Check for weak or default secrets
        weak_patterns = [
            ("JWT_SECRET", ["your-secret-key-here", "secret", "changeme", "password"]),
            ("API_KEY", ["your_openai_api_key_here", "sk-...", "REPLACE_WITH"]),
            ("ENCRYPTION_KEY", ["key", "secret", "changeme"]),
            ("PASSWORD", ["password", "admin", "123456", "changeme"])
        ]

        lines = content.split('\n')
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if line and not line.startswith('#'):
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()

                    # Check for secrets
                    if any(secret_key in key.upper() for secret_key in ["SECRET", "KEY", "PASSWORD", "TOKEN"]):
                        report["secrets_found"].append({"key": key, "line": line_num})

                    # Check for weak values
                    for pattern_key, weak_values in weak_patterns:
                        if pattern_key in key.upper():
                            if any(weak in value for weak in weak_values):
                                report["weak_secrets"].append({
                                    "key": key,
                                    "line": line_num,
                                    "issue": "Uses default or weak value"
                                })

        # Calculate security score
        total_secrets = len(report["secrets_found"])
        weak_secrets = len(report["weak_secrets"])

        if total_secrets > 0:
            report["score"] = max(0, 100 - (weak_secrets * 100 // total_secrets))
        else:
            report["score"] = 100

        # Generate recommendations
        if weak_secrets > 0:
            report["recommendations"].append(
                f"Replace {weak_secrets} weak/default secrets with secure random values"
            )

        if report["score"] < 80:
            report["recommendations"].append("Environment security score is below 80% - immediate action required")

        self.audit_log("environment_validated", {
            "file_path": env_path,
            "secrets_found": total_secrets,
            "weak_secrets": weak_secrets,
            "security_score": report["score"]
        })

        return report

    def generate_secure_env_template(self, output_path: str = ".env.secure") -> bool:
        """
        Generate secure environment template with random secrets

        Args:
            output_path: Path for new secure environment file

        Returns:
            True if successful
        """
        try:
            secure_config = {
                "JWT_SECRET": self.generate_secure_secret(64),
                "MASTER_ENCRYPTION_KEY": self.generate_secure_secret(32),
                "DB_ENCRYPTION_KEY": self.generate_secure_secret(32),
                "FINGPT_API_KEY": self.generate_api_key("fingpt", 32),
                "BACKUP_ENCRYPTION_KEY": self.generate_secure_secret(32),
                "EMERGENCY_SHUTDOWN_KEY": self.generate_secure_secret(16)
            }

            template_content = """# NovaSignal Desktop - Secure Environment Configuration
# Generated by NovaSignal Security Manager
# IMPORTANT: Customize all values marked with REPLACE_WITH_*

"""

            for key, value in secure_config.items():
                template_content += f"{key}={value}\n"

            template_content += """
# API Keys - Replace with actual values
OPENAI_API_KEY=sk-REPLACE_WITH_ACTUAL_OPENAI_API_KEY
ANTHROPIC_API_KEY=sk-ant-REPLACE_WITH_ACTUAL_ANTHROPIC_KEY
HUGGINGFACE_API_KEY=hf_REPLACE_WITH_ACTUAL_HF_TOKEN

# Database Configuration
DATABASE_URL=postgresql://username:REPLACE_WITH_SECURE_PASSWORD@localhost:5432/novasignal_db
REDIS_PASSWORD=REPLACE_WITH_SECURE_REDIS_PASSWORD

# Additional security settings
SESSION_TIMEOUT_MINUTES=60
MAX_LOGIN_ATTEMPTS=5
ENABLE_AUDIT_LOG=true
"""

            with open(output_path, 'w') as f:
                f.write(template_content)

            self.audit_log("secure_env_generated", {
                "output_path": output_path,
                "secrets_generated": len(secure_config)
            })

            return True

        except Exception as e:
            self.audit_log("secure_env_generation_failed", {
                "error": str(e)
            }, level="ERROR")
            return False

    # =================================================================
    # MIGRATION UTILITIES
    # =================================================================

    def create_migration_script(self, source_config: str, target_config: str) -> str:
        """
        Create migration script for upgrading security

        Args:
            source_config: Current configuration file
            target_config: Target secure configuration

        Returns:
            Migration script content
        """
        migration_script = f"""#!/usr/bin/env python3
\"\"\"
NovaSignal Security Migration Script
Generated: {datetime.now().isoformat()}

This script migrates from insecure configuration to secure implementation.
\"\"\"

import os
import shutil
from security_manager import NovaSignalSecurityManager

def main():
    print("🔒 NovaSignal Security Migration Starting...")

    # Initialize security manager
    security_manager = NovaSignalSecurityManager()

    # Step 1: Backup existing configuration
    if os.path.exists("{source_config}"):
        backup_path = "{source_config}.backup_" + datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2("{source_config}", backup_path)
        print(f"✅ Backed up existing config to {{backup_path}}")

    # Step 2: Generate secure configuration
    if security_manager.generate_secure_env_template("{target_config}"):
        print(f"✅ Generated secure configuration: {target_config}")
    else:
        print("❌ Failed to generate secure configuration")
        return False

    # Step 3: Validate new configuration
    report = security_manager.validate_environment_security("{target_config}")
    print(f"🔍 Security Score: {{report['score']}}/100")

    if report['weak_secrets']:
        print("⚠️  Warning: Some secrets still need manual replacement:")
        for secret in report['weak_secrets']:
            print(f"   - {{secret['key']}} (line {{secret['line']}})")

    print("\\n🎯 Migration completed successfully!")
    print(f"📝 Next steps:")
    print(f"   1. Review and customize {target_config}")
    print(f"   2. Replace all REPLACE_WITH_* placeholders")
    print(f"   3. Update your application to use the new config")
    print(f"   4. Test all functionality")
    print(f"   5. Remove the old configuration file")

    return True

if __name__ == "__main__":
    main()
"""

        return migration_script

# =================================================================
# UTILITY FUNCTIONS
# =================================================================

def setup_security_for_novasignal(config_dir: str = ".") -> NovaSignalSecurityManager:
    """
    Setup security manager for NovaSignal Desktop

    Args:
        config_dir: Configuration directory

    Returns:
        Configured security manager
    """
    security_manager = NovaSignalSecurityManager(
        config_path=os.path.join(config_dir, ".env")
    )

    return security_manager

def validate_and_fix_security(project_root: str = ".") -> Dict[str, Any]:
    """
    Validate and fix security issues in NovaSignal project

    Args:
        project_root: Project root directory

    Returns:
        Security validation and fix report
    """
    security_manager = setup_security_for_novasignal(project_root)

    # Validate current environment
    env_path = os.path.join(project_root, ".env")
    report = security_manager.validate_environment_security(env_path)

    # Generate secure template if needed
    if report["score"] < 80:
        secure_path = os.path.join(project_root, ".env.secure")
        security_manager.generate_secure_env_template(secure_path)
        report["secure_template_generated"] = secure_path

    return report

if __name__ == "__main__":
    # Demo usage
    print("🔒 NovaSignal Security Manager Demo")

    # Initialize security manager
    sm = NovaSignalSecurityManager()

    # Demo password hashing
    print("\\n📝 Password Hashing Demo:")
    password = "SecurePassword123!"
    hashed, salt = sm.hash_password(password)
    print(f"✅ Password hashed using Argon2id")
    print(f"✅ Verification: {sm.verify_password(password, hashed, salt)}")

    # Demo encryption
    print("\\n🔒 Encryption Demo:")
    data = "Sensitive financial data"
    key = sm.generate_encryption_key()
    encrypted = sm.encrypt_data(data, key)
    decrypted = sm.decrypt_data(encrypted, key)
    print(f"✅ Data encrypted and decrypted successfully")

    # Demo secret generation
    print("\\n🗝️  Secret Generation Demo:")
    secret = sm.generate_secure_secret(32)
    api_key = sm.generate_api_key("nsk", 32)
    print(f"✅ Generated secure secret and API key")

    print("\\n🎯 Security Manager ready for production use!")
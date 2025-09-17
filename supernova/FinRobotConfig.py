"""
Secure FinRobot configuration management.
Replaces insecure JSON key loading with environment-based configuration.
"""
import os
import logging
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv, find_dotenv

logger = logging.getLogger(__name__)

class FinRobotConfig:
    """Secure configuration manager for FinRobot integration."""

    def __init__(self):
        # Load environment variables
        try:
            load_dotenv(find_dotenv(usecwd=True), override=False)
        except Exception as e:
            logger.warning(f"Could not load .env file: {e}")

        self.config = self._build_secure_config()

    def _build_secure_config(self) -> Dict[str, Any]:
        """Build secure configuration from environment variables."""

        # OpenAI Configuration
        openai_key = os.getenv("OPENAI_API_KEY", "").strip().strip('"').strip("'")
        openai_org = os.getenv("OPENAI_ORG_ID", "").strip()

        # Model Configuration
        default_model = os.getenv("FINROBOT_LLM_MODEL", "gpt-4o-mini")
        temperature = float(os.getenv("FINROBOT_TEMPERATURE", "0.5"))
        timeout = int(os.getenv("FINROBOT_TIMEOUT", "120"))

        # Financial Data API Keys
        finnhub_key = os.getenv("FINNHUB_API_KEY", "").strip()
        sec_api_key = os.getenv("SEC_API_KEY", "").strip()

        config = {
            "llm_config": {
                "config_list": [],
                "timeout": timeout,
                "temperature": temperature,
            },
            "api_keys": {},
            "models": {
                "default": default_model,
                "fallback": "gpt-3.5-turbo"
            }
        }

        # Add OpenAI configuration if available
        if openai_key:
            openai_config = {
                "model": default_model,
                "api_key": openai_key
            }
            if openai_org:
                openai_config["organization"] = openai_org

            config["llm_config"]["config_list"].append(openai_config)
            config["api_keys"]["openai"] = openai_key
            logger.info("OpenAI configuration loaded")
        else:
            logger.warning("OPENAI_API_KEY not found in environment")

        # Add financial data API keys if available
        if finnhub_key:
            config["api_keys"]["finnhub"] = finnhub_key
            logger.info("Finnhub API key loaded")

        if sec_api_key:
            config["api_keys"]["sec_api"] = sec_api_key
            logger.info("SEC API key loaded")

        return config

    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration for FinRobot agents."""
        return self.config["llm_config"]

    def get_api_key(self, service: str) -> Optional[str]:
        """Get API key for a specific service."""
        return self.config["api_keys"].get(service)

    def has_openai_config(self) -> bool:
        """Check if OpenAI configuration is available."""
        return bool(self.config["llm_config"]["config_list"])

    def get_model_config(self) -> Dict[str, str]:
        """Get model configuration."""
        return self.config["models"]

    def validate_config(self) -> List[str]:
        """Validate configuration and return list of warnings."""
        warnings = []

        if not self.has_openai_config():
            warnings.append("OpenAI API key not configured - FinRobot will not be available")

        if not self.get_api_key("finnhub"):
            warnings.append("Finnhub API key not configured - market data features limited")

        if not self.get_api_key("sec_api"):
            warnings.append("SEC API key not configured - SEC filing features limited")

        return warnings

    def register_finrobot_keys(self) -> bool:
        """Register API keys with FinRobot if available."""
        try:
            # Try to import FinRobot utilities
            from finrobot.utils import register_keys_from_json

            # Create temporary config dict for FinRobot
            temp_config = {}

            if self.get_api_key("openai"):
                temp_config["OPENAI_API_KEY"] = self.get_api_key("openai")

            if self.get_api_key("finnhub"):
                temp_config["FINNHUB_API_KEY"] = self.get_api_key("finnhub")

            if self.get_api_key("sec_api"):
                temp_config["SEC_API_KEY"] = self.get_api_key("sec_api")

            if temp_config:
                # Create a temporary file for FinRobot's expected format
                import tempfile
                import json

                with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
                    json.dump(temp_config, f)
                    temp_file = f.name

                try:
                    register_keys_from_json(temp_file)
                    logger.info("FinRobot API keys registered successfully")
                    return True
                finally:
                    # Clean up temporary file
                    try:
                        os.unlink(temp_file)
                    except Exception:
                        pass

            return False

        except ImportError:
            logger.info("FinRobot utils not available - using direct API key management")
            return False
        except Exception as e:
            logger.warning(f"Could not register FinRobot API keys: {e}")
            return False


# Global configuration instance
_finrobot_config = None

def get_finrobot_config() -> FinRobotConfig:
    """Get global FinRobot configuration instance."""
    global _finrobot_config
    if _finrobot_config is None:
        _finrobot_config = FinRobotConfig()
    return _finrobot_config

def validate_finrobot_setup() -> List[str]:
    """Validate FinRobot setup and return warnings."""
    config = get_finrobot_config()
    return config.validate_config()
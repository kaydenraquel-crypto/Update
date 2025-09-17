"""
Unit tests for FinRobot configuration management.
"""
import pytest
import os
from unittest.mock import patch, mock_open
from supernova.FinRobotConfig import FinRobotConfig, get_finrobot_config


class TestFinRobotConfig:
    """Test the FinRobotConfig class."""

    @patch.dict(os.environ, {
        "OPENAI_API_KEY": "test-openai-key",
        "FINROBOT_LLM_MODEL": "gpt-4",
        "FINROBOT_TEMPERATURE": "0.7",
        "FINROBOT_TIMEOUT": "60",
        "FINNHUB_API_KEY": "test-finnhub-key"
    })
    def test_config_initialization(self):
        """Test configuration initialization with environment variables."""
        config = FinRobotConfig()

        assert config.get_api_key("openai") == "test-openai-key"
        assert config.get_api_key("finnhub") == "test-finnhub-key"
        assert config.has_openai_config() is True

        llm_config = config.get_llm_config()
        assert llm_config["temperature"] == 0.7
        assert llm_config["timeout"] == 60
        assert len(llm_config["config_list"]) == 1
        assert llm_config["config_list"][0]["model"] == "gpt-4"

    @patch.dict(os.environ, {}, clear=True)
    def test_config_without_api_keys(self):
        """Test configuration without API keys."""
        config = FinRobotConfig()

        assert config.get_api_key("openai") is None
        assert config.has_openai_config() is False

        warnings = config.validate_config()
        assert any("OpenAI API key not configured" in warning for warning in warnings)

    def test_validate_config_with_missing_keys(self):
        """Test configuration validation with missing keys."""
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}, clear=True):
            config = FinRobotConfig()
            warnings = config.validate_config()

            assert any("Finnhub API key not configured" in warning for warning in warnings)
            assert any("SEC API key not configured" in warning for warning in warnings)

    def test_model_config(self):
        """Test model configuration."""
        config = FinRobotConfig()
        model_config = config.get_model_config()

        assert "default" in model_config
        assert "fallback" in model_config
        assert model_config["fallback"] == "gpt-3.5-turbo"

    def test_global_config_singleton(self):
        """Test that get_finrobot_config returns the same instance."""
        config1 = get_finrobot_config()
        config2 = get_finrobot_config()

        assert config1 is config2

    @patch('supernova.FinRobotConfig.tempfile.NamedTemporaryFile')
    @patch('supernova.FinRobotConfig.json.dump')
    def test_register_finrobot_keys_success(self, mock_json_dump, mock_tempfile):
        """Test successful FinRobot key registration."""
        # Mock the temporary file
        mock_file = mock_open()
        mock_tempfile.return_value.__enter__.return_value = mock_file.return_value
        mock_tempfile.return_value.__enter__.return_value.name = "/tmp/test.json"

        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
            config = FinRobotConfig()

            # Mock the FinRobot register function
            with patch('supernova.FinRobotConfig.register_keys_from_json') as mock_register:
                result = config.register_finrobot_keys()
                assert result is True
                mock_register.assert_called_once()

    def test_register_finrobot_keys_import_error(self):
        """Test FinRobot key registration when FinRobot is not available."""
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
            config = FinRobotConfig()

            # Mock import error
            with patch('supernova.FinRobotConfig.register_keys_from_json', side_effect=ImportError):
                result = config.register_finrobot_keys()
                assert result is False
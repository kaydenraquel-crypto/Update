from dataclasses import dataclass
import os
from functools import lru_cache


@dataclass
class WebSettings:
    """SuperNova Web backend settings (env-driven)."""

    # Core
    log_level: str = "INFO"

    # Security / Auth
    jwt_secret: str = "your-super-secret-jwt-key-change-this"

    # Payments
    stripe_secret_key: str = "sk_test_..."

    # Storage / Infra
    database_url: str = "sqlite:///./supernova_web.db"
    redis_url: str = "redis://localhost:6379"

    # Compatibility
    desktop_api_key: str = "desktop-pro-key"

    # CORS
    cors_allow_origins: str = "*"


@lru_cache(maxsize=1)
def get_settings() -> WebSettings:
    return WebSettings(
        log_level=os.getenv("SUPERNOVA_LOG_LEVEL", "INFO"),
        jwt_secret=os.getenv("JWT_SECRET", "your-super-secret-jwt-key-change-this"),
        stripe_secret_key=os.getenv("STRIPE_SECRET_KEY", "sk_test_..."),
        database_url=os.getenv("DATABASE_URL", "sqlite:///./supernova_web.db"),
        redis_url=os.getenv("REDIS_URL", "redis://localhost:6379"),
        desktop_api_key=os.getenv("DESKTOP_API_KEY", "desktop-pro-key"),
        cors_allow_origins=os.getenv("CORS_ALLOW_ORIGINS", "*"),
    )

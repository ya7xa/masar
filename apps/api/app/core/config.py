from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configuration comes from environment variables. Nothing secret has a default."""

    model_config = SettingsConfigDict(env_prefix="MASAR_", env_file=None, extra="ignore")

    environment: Literal["development", "test", "staging", "production"] = "development"
    database_url: str = Field(
        default="postgresql+asyncpg://masar:masar@localhost:5432/masar",
        description="SQLAlchemy async URL for the application role",
    )
    db_pool_size: int = 10
    db_max_overflow: int = 10

    # OIDC (Keycloak). When issuer is empty, authenticated endpoints return 401.
    oidc_issuer: str = ""
    oidc_audience: str = "masar-api"
    oidc_jwks_url: str = ""
    oidc_jwks_cache_seconds: int = 600

    valkey_url: str = ""
    rate_limit_per_minute: int = 120

    # Labelled demo records. Refused outright in production (see validator).
    load_demo_data: bool = False

    public_site_url: str = "http://localhost:3000"
    stale_after_days: int = 90
    max_request_bytes: int = 64 * 1024

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    mail_from: str = "no-reply@example.invalid"

    log_level: str = "INFO"

    @model_validator(mode="after")
    def _production_guards(self) -> "Settings":
        if self.environment == "production":
            if self.load_demo_data:
                raise ValueError("Demo data must never be loaded in production")
            if not self.oidc_issuer:
                raise ValueError("MASAR_OIDC_ISSUER is required in production")
        return self

    @property
    def jwks_url(self) -> str:
        if self.oidc_jwks_url:
            return self.oidc_jwks_url
        return f"{self.oidc_issuer.rstrip('/')}/protocol/openid-connect/certs"


@lru_cache
def get_settings() -> Settings:
    return Settings()

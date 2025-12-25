"""Configuration management"""

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _get_env_file() -> str:
    """Get environment file based on OSS_ENV"""
    env = os.getenv("OSS_ENV", "")
    if env:
        env_file = f".env.{env}"
        if Path(env_file).exists():
            return env_file
    return ".env"


class Settings(BaseSettings):
    """Unified application settings"""

    model_config = SettingsConfigDict(
        env_prefix="OSS_",
        env_file=_get_env_file(),
        extra="ignore",
    )

    # Storage configuration
    backend_type: Literal["minio"] = Field(
        default="minio",
        description="Storage backend type",
    )
    endpoint: str = Field(
        default="localhost:9000",
        description="Storage server endpoint",
    )
    access_key: str = Field(
        default="minioadmin",
        description="Access key",
    )
    secret_key: str = Field(
        default="minioadmin",
        description="Secret key",
    )
    secure: bool = Field(
        default=False,
        description="Use HTTPS",
    )
    region: str | None = Field(
        default=None,
        description="Region",
    )

    # Authentication configuration
    jwt_public_key: str | None = Field(
        default=None,
        description="RSA public key content (PEM format)",
    )
    jwt_public_key_path: str | None = Field(
        default=None,
        description="Path to RSA public key file",
    )
    jwt_audience: str = Field(
        default="oss-mcp",
        description="JWT audience",
    )

    # Server configuration
    host: str = Field(
        default="0.0.0.0",
        description="Server host",
    )
    port: int = Field(
        default=8000,
        description="Server port",
    )

    # Logging configuration
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO",
        description="Log level",
    )
    log_format: Literal["json", "text"] = Field(
        default="json",
        description="Log format (json for structured logging)",
    )
    log_include_payloads: bool = Field(
        default=False,
        description="Include request/response payloads in logs",
    )

    @model_validator(mode="after")
    def validate_jwt_config(self) -> "Settings":
        """Validate JWT configuration"""
        if not self.jwt_public_key and not self.jwt_public_key_path:
            raise ValueError(
                "JWT public key not configured. Set OSS_JWT_PUBLIC_KEY or OSS_JWT_PUBLIC_KEY_PATH"
            )
        return self

    def get_public_key(self) -> str:
        """Get public key content from config or file"""
        if self.jwt_public_key:
            return self.jwt_public_key

        if self.jwt_public_key_path:
            path = Path(self.jwt_public_key_path)
            if path.exists():
                return path.read_text()

        raise ValueError("JWT public key file not found")


@lru_cache
def get_settings() -> Settings:
    """Get settings singleton"""
    return Settings()

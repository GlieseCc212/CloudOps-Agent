"""Typed, environment-driven application configuration."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "CloudOps-Agent"
    environment: str = "plan-only"
    log_level: str = "INFO"
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_api_key: str = ""
    allow_real_deploy: bool = False
    history_db_path: str = "cloudops_history.db"
    terraform_dir: str = "generated_terraform"
    sandbox_dir: str = "generated_apps"

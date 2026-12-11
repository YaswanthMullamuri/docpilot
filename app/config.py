import os

from pydantic_settings import BaseSettings, SettingsConfigDict

# DOCPILOT_PROFILE=cloud|local also loads .env.cloud / .env.local on top of .env,
# so one shell variable switches which Langfuse (and keys) the app talks to.
_profile = os.getenv("DOCPILOT_PROFILE", "")
ENV_FILES = (".env", f".env.{_profile}") if _profile else (".env",)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILES, extra="ignore")

    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_base_url: str = "https://cloud.langfuse.com"

    openai_api_key: str = ""
    anthropic_api_key: str = ""
    github_token: str = ""

    app_env: str = "development"
    router_model: str = "gpt-4o-mini"
    answer_model: str = "claude-haiku-5-5"
    chroma_path: str = "chroma_db"


settings = Settings()

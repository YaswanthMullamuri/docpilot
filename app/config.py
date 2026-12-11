from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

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

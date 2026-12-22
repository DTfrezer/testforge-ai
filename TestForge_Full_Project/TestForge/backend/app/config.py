from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "TestForge"
    database_url: str = "sqlite:///./testforge.db"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    workspace_dir: str = "./workspace"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

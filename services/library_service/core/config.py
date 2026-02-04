from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Library Service"
    database_url: str = "sqlite:///./data/library.db"


settings = Settings()

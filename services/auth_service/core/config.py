from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Auth Service"
    database_url: str = "sqlite:///./data/auth.db"
    # JWT (env: JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRE_MINUTES)
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 30


settings = Settings()

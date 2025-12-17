from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./blog.db"
    SECRET_KEY: str = "dev-secret"
    SESSION_SECRET: str = "CHANGE_ME_TO_SOMETHING_SECRET"
    REDIS_URL: str = "redis://localhost:6379/0"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

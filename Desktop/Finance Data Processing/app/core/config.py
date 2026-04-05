from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./finance_data.db"

    SECRET_KEY: str = "change-me"  # override in .env before deploying
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    API_V1_PREFIX: str = "/api/v1"

    model_config = {"env_file": ".env"}


settings = Settings()
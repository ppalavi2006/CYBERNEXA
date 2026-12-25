from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "CYBERNEXA"
    APP_VERSION: str = "1.0.0"
    API_PREFIX: str = ""

    MODEL_PROVIDER: str = "mock"
    MODEL_ID: str = "mock-model"

    MAX_MESSAGE_LENGTH: int = 2000
    MAX_HISTORY_MESSAGES: int = 20

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
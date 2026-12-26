import os


class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "CYBERNEXA")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")

    MODEL_PROVIDER: str = os.getenv("MODEL_PROVIDER", "lora")
    MODEL_ID: str = os.getenv("MODEL_ID", "Qwen/Qwen2.5-3B-Instruct")
    MODEL_ADAPTER_PATH: str = os.getenv(
        "MODEL_ADAPTER_PATH", "Paras178/cybernexa-final-adapter-v2"
    )


settings = Settings()
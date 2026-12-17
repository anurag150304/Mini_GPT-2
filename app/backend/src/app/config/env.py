from pydantic_settings import BaseSettings, SettingsConfigDict
import os


class Settings(BaseSettings):
    APP_TITLE: str = "Mini GPT_2"
    CLIENT_URL: str = "http://localhost:3000"
    API_PREFIX: str = "/api/v1"

    model_config = SettingsConfigDict(
        env_file=(
            ".env",
            os.path.join(
                os.path.dirname(
                    os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
                ),
                ".env",
            ),
        ),
        env_file_encoding="utf-8",
        extra="ignore",
    )


env = Settings()

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # App
    app_name: str = "MusicApp API"
    debug: bool = True

    # Database
    database_url: str = "sqlite:///./music_app.db"

    # JWT — change SECRET_KEY before any real deployment
    secret_key: str = "change-me-before-production-use"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours for dev convenience

    # Audio
    audio_dir: str = "./audio"
    mock_audio: bool = True  # Set False when real files are present

    class Config:
        env_file = ".env"          # Overrides via .env file
        env_file_encoding = "utf-8"


settings = Settings()

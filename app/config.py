# App settings, loaded from the .env file in the project root.
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Each field maps to a .env key with the same name (case doesn't matter).
    # The type converts the value, e.g. DATABASE_PORT="5432" becomes the int 5432.
    # A missing key stops the app at startup with "Field required".
    database_hostname: str
    database_port: int
    database_name: str
    database_username: str
    database_password: str

    # JWT settings, used in oauth2.py
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

    # The path is relative to where the app is started, so run it from the project root
    model_config = SettingsConfigDict(env_file=".env")


# Created once at import; other files use: from .config import settings
settings = Settings()

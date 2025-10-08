from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class RunConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True


class DatabaseConfig(BaseModel):
    # URL подключения к БД (по умолчанию SQLite, чтобы не падало без .env)
    url: str = "sqlite+aiosqlite:///./database.db"
    echo: bool = True
    future: bool = True


class UrlPrefix(BaseModel):
    prefix: str = "/api"
    test: str = "/test"
    posts: str = "/posts"
    recipes: str = "/recipes"


class Settings(BaseSettings):
    """Главный конфиг приложения"""

    # --- Настройки чтения .env ---
    model_config = SettingsConfigDict(
        env_file=(".env", ".env.template"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="APP_CONFIG__",
    )

    # --- Подконфиги ---
    run: RunConfig = RunConfig()
    url: UrlPrefix = UrlPrefix()
    db: DatabaseConfig = DatabaseConfig()  # <-- теперь с дефолтом, не упадёт


# Экземпляр конфига
settings = Settings()

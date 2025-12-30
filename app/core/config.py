from pydantic_settings import BaseSettings, SettingsConfigDict



class Settings(BaseSettings):
    # ✅ Esto hace que lea .env y que NO pete si hay variables extra
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    refresh_cooldown_seconds: int = 0  # pon 60 si quieres 1 refresh por minuto
    env: str = "dev"

    # ✅ Feed
    product_feed_url: str
    storage_dir: str = "storage"
    max_gzip_mb: int = 200
    max_xml_mb: int = 500

settings = Settings()

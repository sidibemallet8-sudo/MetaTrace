from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "sqlite:///./metatrace.db"
    cors_origins: str = "http://localhost:5173"
    repository_root: str = "./repositories"
    otlp_max_payload_bytes: int = 10 * 1024 * 1024

    @property
    def allowed_origins(self) -> list[str]:
        return [v.strip() for v in self.cors_origins.split(",") if v.strip()]


settings = Settings()

"""Application settings, loaded from environment variables / backend/.env."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/config.py -> parents[2] is the project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"


class Settings(BaseSettings):
    app_name: str = "Traffic Congestion Prediction API"
    api_prefix: str = "/api"
    model_path: str = "models/traffic_model.joblib"
    forecast_model_path: str = "models/forecast_models.joblib"
    data_path: str = "data/raw/TrafficTwoMonth.csv"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    # Optional regex for extra allowed origins, e.g. https://.*\.vercel\.app (Vercel preview URLs)
    cors_origin_regex: str | None = None

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        protected_namespaces=(),
    )

    @staticmethod
    def _resolve(path: str) -> Path:
        p = Path(path)
        return p if p.is_absolute() else PROJECT_ROOT / p

    @property
    def model_file(self) -> Path:
        return self._resolve(self.model_path)

    @property
    def forecast_model_file(self) -> Path:
        return self._resolve(self.forecast_model_path)

    @property
    def data_file(self) -> Path:
        return self._resolve(self.data_path)

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

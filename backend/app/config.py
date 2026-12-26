"""Configuration management for Honeypot Placement backend."""

import json
import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Load .env if present
BASE_DIR = Path(__file__).resolve().parent.parent
env_path = BASE_DIR / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()


class Settings:
    """Application settings with fail-fast validation."""

    def __init__(self) -> None:
        self.BASE_DIR: Path = BASE_DIR
        self.DATABASE_URL: str = os.getenv(
            "DATABASE_URL", f"sqlite:///{BASE_DIR / 'honeypot.db'}"
        )
        # Ensure SQLite path is formatted properly
        if self.DATABASE_URL.startswith("sqlite:///./"):
            rel_part = self.DATABASE_URL.replace("sqlite:///./", "")
            self.DATABASE_URL = f"sqlite:///{BASE_DIR / rel_part}"

        raw_model_path = os.getenv("MODEL_PATH", "./models/ids_model.pkl")
        self.MODEL_PATH: Path = (
            Path(raw_model_path)
            if Path(raw_model_path).is_absolute()
            else (BASE_DIR / raw_model_path).resolve()
        )

        raw_metrics_path = os.getenv("METRICS_PATH", "./models/metrics.json")
        self.METRICS_PATH: Path = (
            Path(raw_metrics_path)
            if Path(raw_metrics_path).is_absolute()
            else (BASE_DIR / raw_metrics_path).resolve()
        )

        self.RAW_DATA_DIR: Path = (BASE_DIR / "data" / "raw").resolve()
        self.PROCESSED_DATA_DIR: Path = (BASE_DIR / "data" / "processed").resolve()
        self.MODELS_DIR: Path = (BASE_DIR / "models").resolve()

        # Ensure directories exist
        self.RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.MODELS_DIR.mkdir(parents=True, exist_ok=True)

        try:
            self.RANDOM_SEED: int = int(os.getenv("RANDOM_SEED", "42"))
        except ValueError as err:
            raise ValueError(f"RANDOM_SEED must be an integer: {err}") from err

        self.HOST: str = os.getenv("HOST", "127.0.0.1")
        try:
            self.PORT: int = int(os.getenv("PORT", "8000"))
        except ValueError as err:
            raise ValueError(f"PORT must be an integer: {err}") from err

        raw_cors = os.getenv("CORS_ORIGINS", '["http://localhost:5173", "http://127.0.0.1:5173"]')
        if isinstance(raw_cors, str):
            try:
                self.CORS_ORIGINS: List[str] = json.loads(raw_cors)
            except json.JSONDecodeError:
                self.CORS_ORIGINS = [item.strip() for item in raw_cors.split(",") if item.strip()]
        else:
            self.CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]


settings = Settings()

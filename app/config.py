"""Конфигурация сервиса из переменных окружения."""

import os
from pathlib import Path

APP_VERSION = os.getenv("APP_VERSION", "dev")
MODEL_PATH = Path(os.getenv("MODEL_PATH", "model/model.joblib"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "info")

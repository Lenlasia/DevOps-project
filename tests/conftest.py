import os
import tempfile
from pathlib import Path

# Модель обучается во временный каталог ДО импорта приложения.
_model_path = Path(tempfile.mkdtemp()) / "model.joblib"
os.environ["MODEL_PATH"] = str(_model_path)
os.environ["APP_VERSION"] = "test"

import pytest
from fastapi.testclient import TestClient

from train import train

train(_model_path)

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c

"""Загрузка артефакта модели и предсказание."""

from pathlib import Path

import joblib


class ModelService:
    def __init__(self) -> None:
        self._bundle: dict | None = None

    @property
    def loaded(self) -> bool:
        return self._bundle is not None

    def load(self, path: Path) -> None:
        # Артефакт создаётся собственным train.py, не пользовательским вводом.
        self._bundle = joblib.load(path)

    @property
    def bundle(self) -> dict:
        if self._bundle is None:
            raise RuntimeError("Model is not loaded")
        return self._bundle

    def predict(self, features: list[float]) -> tuple[int, str, dict[str, float]]:
        clf = self.bundle["model"]
        names = self.bundle["target_names"]
        proba = clf.predict_proba([features])[0]
        class_id = int(proba.argmax())
        probabilities = {n: round(float(p), 4) for n, p in zip(names, proba, strict=True)}
        return class_id, names[class_id], probabilities

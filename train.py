"""Обучение модели и сохранение артефакта (модель + метаданные)."""

import argparse
from datetime import UTC, datetime
from pathlib import Path

import joblib
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

DEFAULT_OUTPUT = Path("model/model.joblib")


def train(output: Path = DEFAULT_OUTPUT, seed: int = 42) -> dict:
    data = load_iris()
    x_train, x_test, y_train, y_test = train_test_split(
        data.data, data.target, test_size=0.2, random_state=seed, stratify=data.target
    )
    clf = RandomForestClassifier(n_estimators=100, random_state=seed)
    clf.fit(x_train, y_train)
    accuracy = float(accuracy_score(y_test, clf.predict(x_test)))

    bundle = {
        "model": clf,
        "algorithm": "RandomForestClassifier",
        "feature_names": ["sepal_length", "sepal_width", "petal_length", "petal_width"],
        "target_names": [str(n) for n in data.target_names],
        "accuracy": round(accuracy, 4),
        "trained_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, output)
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    result = train(args.output)
    print(f"Model saved to {args.output}, accuracy={result['accuracy']}")

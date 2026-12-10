"""Генератор трафика для демонстрации мониторинга.

Запуск: python scripts/traffic.py [секунды] [запросов_в_секунду]
"""

import json
import random
import sys
import time
import urllib.error
import urllib.request

BASE_URL = "http://localhost:8000"


def post_predict(body: dict) -> int:
    req = urllib.request.Request(  # noqa: S310
        f"{BASE_URL}/predict",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:  # noqa: S310
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def random_features() -> dict:
    return {
        "sepal_length": round(random.uniform(4.3, 7.9), 1),  # noqa: S311
        "sepal_width": round(random.uniform(2.0, 4.4), 1),  # noqa: S311
        "petal_length": round(random.uniform(1.0, 6.9), 1),  # noqa: S311
        "petal_width": round(random.uniform(0.1, 2.5), 1),  # noqa: S311
    }


def main() -> None:
    duration = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    rate = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    end = time.time() + duration
    counts: dict[int, int] = {}
    while time.time() < end:
        body = random_features()
        if random.random() < 0.05:  # noqa: S311
            body["petal_width"] = -1  # заведомо неверный запрос -> 422
        code = post_predict(body)
        counts[code] = counts.get(code, 0) + 1
        time.sleep(1 / rate)
    print("Done. Responses by status:", counts)


if __name__ == "__main__":
    main()

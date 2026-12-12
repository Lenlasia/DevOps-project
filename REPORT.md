# Отчёт по итоговому проекту DevOps

Репозиторий: https://github.com/Lenlasia/DevOps-project

Сервис: REST-обёртка над ML-моделью (Iris, RandomForest) на Python и FastAPI.

## Чек-лист допуска к защите

| № | Пункт | Доказательство |
|---|---|---|
| 1 | Публичный Git-репозиторий | https://github.com/Lenlasia/DevOps-project |
| 2 | Нет секретов в коде и истории | [.gitignore](https://github.com/Lenlasia/DevOps-project/blob/main/.gitignore), [.env.example](https://github.com/Lenlasia/DevOps-project/blob/main/.env.example) (`.env` не в Git). Скриншот правил защиты `main`: `docs/screenshots/branch-protection-rules.png` Скриншот раздела Settings → Secrets: `docs/screenshots/github-secrets.png`. Репозиторных секретов нет: workflow используют встроенный `GITHUB_TOKEN`, локальные настройки лежат в `.env` (в `.gitignore`).|
| 3 | README с инструкцией запуска | [README.md](https://github.com/Lenlasia/DevOps-project/blob/main/README.md#быстрый-старт) |
| 4 | Минимум два HTTP-эндпоинта, включая `/health` | [примеры curl](https://github.com/Lenlasia/DevOps-project/blob/main/README.md#api): `/health`, `/predict`, `/model/info`, `/metrics` |
| 5 | CI на push и PR в основную ветку | Зелёный запуск: https://github.com/Lenlasia/DevOps-project/actions/runs/48646226438. Красный PR (упавший тест): https://github.com/Lenlasia/DevOps-project/pull/5, запуск: https://github.com/Lenlasia/DevOps-project/actions/runs/48159089197/job/147806420606?pr=5. Скриншоты: `docs/screenshots/ci-red-pr5-merge-blocked.png`, `docs/screenshots/ci-red-pytest-log.png` |
| 6 | Статический анализатор в CI | [ci.yml](https://github.com/Lenlasia/DevOps-project/blob/main/.github/workflows/ci.yml) (ruff check и ruff format), настройки: [pyproject.toml](https://github.com/Lenlasia/DevOps-project/blob/main/pyproject.toml) |
| 7 | Запуск через `docker compose up` | [docker-compose.yml](https://github.com/Lenlasia/DevOps-project/blob/main/docker-compose.yml), [Dockerfile](https://github.com/Lenlasia/DevOps-project/blob/main/Dockerfile). Скриншот: `docs/screenshots/docker-compose-ps-healthy.png` |
| 8 | Версионированный опубликованный образ | Пакет GHCR: https://github.com/Lenlasia/DevOps-project/pkgs/container/devops-project (теги `1.0.0`, `1.0`, `latest`), релиз: https://github.com/Lenlasia/DevOps-project/releases/tag/v1.0.0, запуск Release: TODO (Actions → Release). Скриншоты: `docs/screenshots/ghcr-package-tags.png`, `docs/screenshots/ghcr-health-1.0.0.png` |
| 9 | Метрики и дашборд Grafana | [prometheus.yml](https://github.com/Lenlasia/DevOps-project/blob/main/monitoring/prometheus.yml), [дашборд](https://github.com/Lenlasia/DevOps-project/blob/main/monitoring/grafana/dashboards/ml-service.json). Скриншоты: `docs/screenshots/prometheus-targets.png`, `docs/screenshots/grafana-dashboard-load.png` |
| 10 | Нагрузочное тестирование с отчётом | [load_test.jmx](https://github.com/Lenlasia/DevOps-project/blob/main/loadtest/load_test.jmx), [RESULTS.md](https://github.com/Lenlasia/DevOps-project/blob/main/loadtest/RESULTS.md). Скриншоты: `docs/screenshots/jmeter-light-summary.png`, `docs/screenshots/jmeter-heavy-summary.png`, `docs/screenshots/jmeter-heavy-w4-summary.png`, `docs/screenshots/grafana-both-runs.png` |

## Использованные инструменты

Python 3.12, FastAPI, scikit-learn, pytest, ruff, Git и GitHub, GitHub Actions, Docker и Docker Compose,
GHCR, Prometheus, Grafana, Apache JMeter.

## Процесс

- **Git:** ветки `feature/*`, Pull Request с шаблоном (Definition of Done), `main` защищён: обязательны PR и проверка `Lint and test`.
- **CI:** ruff, обучение модели, pytest, проверочная сборка образа и smoke-проверка контейнера.
- **Релиз:** SemVer, аннотированный тег `v1.0.0` запускает `release.yml`: сборка и публикация образа, GitHub Release.
- **Образ:** multi-stage сборка, непривилегированный пользователь, `HEALTHCHECK`, OCI-метки с версией и SHA коммита.
- **Мониторинг:** Prometheus и Grafana поднимаются вместе с сервисом, дашборд подключается автоматически.

## Нагрузочное тестирование (кратко)

Стенд: AMD Ryzen 5 5600 (6 ядер), Docker Desktop на Windows, JMeter, Grafana и Prometheus на той же машине.

| Прогон | Потоков | Запросов | Ошибки | Throughput, req/s | Среднее, мс |
|---|---|---|---|---|---|
| Лёгкий | 20 | 14 669 | 0% | 122,2 | 90 |
| Тяжёлый | 100 | 27 716 | 0% | 153,5 | 490 |
| Тяжёлый, 4 воркера | 100 | 76 767 | 0% | 425,8 | 142 |

Выводы: один процесс uvicorn упирается в одно ядро CPU (около 150 запросов в секунду); при перегрузке растёт
задержка, но ошибок нет; 4 воркера дали прирост пропускной способности примерно в 2,8 раза.
Полная таблица (включая p95 и p99) и разбор: [loadtest/RESULTS.md](loadtest/RESULTS.md).

## Известные проблемы

- При нескольких воркерах uvicorn метрики `prometheus_client` занижены (счётчики хранятся в памяти каждого
  процесса); для этого режима нужна настройка `PROMETHEUS_MULTIPROC_DIR`. В основной ветке один воркер.
- Репозиторий в формате Git SHA-256: для `actions/checkout` пришлось задать `GIT_DEFAULT_HASH=sha256`.
- Локально `pypi.org` недоступен из контейнеров Docker на машине автора: для локальной сборки используется
  зеркало через `PIP_INDEX_URL` в `.env`; в CI сборка идёт с официального индекса.
- Перцентили времени ответа в Grafana приблизительные из-за грубых бакетов гистограмм; для замеров использованы данные JMeter.

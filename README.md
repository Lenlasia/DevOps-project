# DevOps-project

![CI](https://github.com/Lenlasia/DevOps-project/actions/workflows/ci.yml/badge.svg)

REST-сервис над ML-моделью (классификация ирисов, `RandomForest` из scikit-learn) с полным DevOps-процессом:
CI на GitHub Actions со статическим анализом, Docker и Docker Compose, публикация версионированного образа в GHCR,
мониторинг Prometheus + Grafana и нагрузочное тестирование JMeter.

## Архитектура

```mermaid
flowchart LR
    DEV[Разработчик] -->|push / PR| GIT[GitHub]
    GIT --> CI[GitHub Actions: ruff, pytest, docker build]
    GIT -->|тег vX.Y.Z| REL[Release workflow]
    REL --> REG[(GHCR: образ)]
    REG --> APP[Сервис :8000]
    APP -->|/metrics| PROM[Prometheus :9090]
    PROM --> GRAF[Grafana :3000]
    JM[JMeter] -->|нагрузка| APP
```

## Быстрый старт

Нужны Docker и Docker Compose.

```bash
git clone https://github.com/Lenlasia/DevOps-project.git
cd DevOps-project
cp .env.example .env          # Windows: copy .env.example .env
docker compose up --build -d
docker compose ps             # все сервисы Up, app в статусе healthy
```

| Сервис | Адрес |
|---|---|
| API и Swagger | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana (дашборд «ML Service») | http://localhost:3000 (логин и пароль из `.env`, по умолчанию `admin` / `admin`) |

Остановка: `docker compose down -v`.

Если при сборке `pip` не может открыть `pypi.org` из контейнера (ошибка TLS `unexpected eof`), укажите
рабочее зеркало индекса в `.env`, например `PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple`.
Либо не собирайте образ, а запустите готовый (см. ниже).

### Запуск готового образа из GHCR

```bash
docker run --rm -p 8000:8000 ghcr.io/lenlasia/devops-project:1.0.0
curl http://localhost:8000/health
```

### Локальная разработка без Docker

Нужен Python 3.12.

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python train.py                  # создаёт model/model.joblib
uvicorn app.main:app --reload
pytest
ruff check . && ruff format --check .
```

## API

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/health` | Состояние сервиса, версия, признак загруженной модели |
| POST | `/predict` | Предсказание класса по четырём признакам |
| GET | `/model/info` | Алгоритм, точность, признаки, классы |
| GET | `/metrics` | Метрики Prometheus |

Примеры (в Windows `cmd` проще использовать Swagger: http://localhost:8000/docs):

```bash
curl http://localhost:8000/health
# {"status":"ok","app_version":"dev","model_loaded":true}

curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" \
  -d '{"sepal_length":6.9,"sepal_width":3.1,"petal_length":5.8,"petal_width":2.1}'
# {"predicted_class":"virginica","class_id":2,"probabilities":{...}}

curl -i -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d '{"sepal_length":-1}'
# HTTP/1.1 422 Unprocessable Entity
```

Переменные окружения: `APP_VERSION`, `MODEL_PATH`, `LOG_LEVEL`. Секретов в коде нет;
пароль Grafana и локальные настройки берутся из `.env` (в Git не попадает, шаблон в `.env.example`).

## Структура репозитория

```
app/                      сервис (FastAPI): main, model, schemas, config
train.py                  обучение модели и сохранение артефакта
tests/                    pytest
scripts/traffic.py        генератор трафика для демонстрации мониторинга
monitoring/               конфигурация Prometheus и Grafana (provisioning, дашборд)
loadtest/                 сценарий JMeter и RESULTS.md
docs/screenshots/         скриншоты для отчёта
Dockerfile, docker-compose.yml
.github/workflows/        ci.yml, release.yml
REPORT.md, CHANGELOG.md
```

## Git-процесс

- `main` защищён: прямой push запрещён, слияние только через Pull Request с зелёной проверкой CI
  (`Lint and test`). Работа идёт в ветках `feature/*`, шаблон PR содержит Definition of Done.
- Репозиторий использует формат объектов Git SHA-256, поэтому в workflow на шаге `actions/checkout`
  задана переменная `GIT_DEFAULT_HASH=sha256`.

## CI/CD

| Workflow | Триггер | Что делает |
|---|---|---|
| `ci.yml` | push и PR в `main` | ruff (линт и формат), обучение модели, pytest, проверочная сборка образа с запуском контейнера и проверкой `/health` |
| `release.yml` | тег `vX.Y.Z` | сборка и публикация образа в GHCR (теги `X.Y.Z`, `X.Y`, `latest`), создание GitHub Release |

## Версионирование

SemVer (`MAJOR.MINOR.PATCH`), история изменений в [CHANGELOG.md](CHANGELOG.md). Выпуск версии:

```bash
git tag -a v1.0.0 -m "Release 1.0.0"
git push origin v1.0.0
```

Образ содержит OCI-метки `org.opencontainers.image.version` и `org.opencontainers.image.revision`
(SHA коммита), версия также видна в ответах `/health` и `/model/info`.

## Docker-образ

- Multi-stage: окружение и обучение модели в builder, в итоговый образ попадают только venv, модель и код.
- Базовый образ `python:3.12-slim`, запуск от непривилегированного пользователя, `HEALTHCHECK`,
  `CMD` в exec-форме (uvicorn — PID 1), `.dockerignore`.

## Мониторинг

Prometheus собирает `/metrics` каждые 5 секунд. Дашборд «ML Service» подключается автоматически
(provisioning): доступность (`up`), RPS, доля ответов 5xx, p50/p95/p99 времени ответа, ответы по классам
статусов, распределение предсказанных классов (`predictions_total`), время инференса
(`prediction_latency_seconds`). Для демонстрации можно запустить `python scripts/traffic.py 180 10`.

## Нагрузочное тестирование

Сценарий `loadtest/load_test.jmx`: `POST /predict` со случайными признаками (пауза 100 мс) и `GET /health`.
Параметры задаются через `-Jthreads`, `-Jramp`, `-Jduration`.

```bash
jmeter -n -t loadtest/load_test.jmx -l loadtest/results/light.jtl -e -o loadtest/results/report-light \
  -Jthreads=20 -Jramp=30 -Jduration=120
```

Результаты и выводы: [loadtest/RESULTS.md](loadtest/RESULTS.md).

## Известные ограничения

- Модель обучена на небольшом учебном датасете, точность не является целью проекта.
- Одна реплика сервиса и один процесс uvicorn: потолок около 150 запросов в секунду (упирается в одно ядро CPU).
  С `--workers 4` пропускная способность выросла примерно втрое, но метрики `prometheus_client`
  при нескольких воркерах занижены (нужен многопроцессорный режим `PROMETHEUS_MULTIPROC_DIR`),
  поэтому в основной ветке оставлен один воркер.
- Локально `pypi.org` может быть недоступен из контейнеров (см. «Быстрый старт»); в CI сборка идёт с официального индекса.
- Нет алертов и оркестратора (Kubernetes).

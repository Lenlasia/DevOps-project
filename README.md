# DevOps-project

REST-сервис над ML-моделью (классификация ирисов, RandomForest) для итогового проекта по DevOps.

## Локальный запуск

```bash
conda create -n ml-service python=3.12 -y
conda activate ml-service
pip install -r requirements-dev.txt
python train.py
uvicorn app.main:app --reload
```

Swagger: http://localhost:8000/docs

## Эндпоинты

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/health` | Состояние сервиса |
| POST | `/predict` | Предсказание класса |
| GET | `/model/info` | Информация о модели |
| GET | `/metrics` | Метрики Prometheus |
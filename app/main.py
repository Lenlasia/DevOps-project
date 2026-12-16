import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Histogram
from prometheus_fastapi_instrumentator import Instrumentator

from app import config
from app.model import ModelService
from app.schemas import HealthResponse, IrisFeatures, ModelInfo, PredictionResponse

logging.basicConfig(level=config.LOG_LEVEL.upper(), format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("ml-service")

PREDICTIONS = Counter("predictions_total", "Number of predictions by class", ["predicted_class"])
PREDICTION_LATENCY = Histogram(
    "prediction_latency_seconds",
    "Time spent in model inference",
    buckets=(0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1),
)

model_service = ModelService()


@asynccontextmanager
async def lifespan(_: FastAPI):
    if config.MODEL_PATH.exists():
        model_service.load(config.MODEL_PATH)
        log.info("Model loaded from %s", config.MODEL_PATH)
    else:
        log.error("Model file not found: %s (run train.py)", config.MODEL_PATH)
    yield


app = FastAPI(title="ML Service (DevOps demo)", version=config.APP_VERSION, lifespan=lifespan)
Instrumentator(excluded_handlers=["/metrics"]).instrument(app).expose(app, include_in_schema=False)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok" if model_service.loaded else "degraded",
        app_version=config.APP_VERSION,
        model_loaded=model_service.loaded,
    )


@app.get("/model/info", response_model=ModelInfo)
def model_info() -> ModelInfo:
    if not model_service.loaded:
        raise HTTPException(status_code=503, detail="Model is not loaded")
    b = model_service.bundle
    return ModelInfo(
        app_version=config.APP_VERSION,
        algorithm=b["algorithm"],
        accuracy=b["accuracy"],
        trained_at=b["trained_at"],
        features=b["feature_names"],
        classes=b["target_names"],
    )


@app.post("/predict", response_model=PredictionResponse)
def predict(payload: IrisFeatures) -> PredictionResponse:
    if not model_service.loaded:
        raise HTTPException(status_code=503, detail="Model is not loaded")
    features = [
        payload.sepal_length,
        payload.sepal_width,
        payload.petal_length,
        payload.petal_width,
    ]
    start = time.perf_counter()
    class_id, class_name, probabilities = model_service.predict(features)
    PREDICTION_LATENCY.observe(time.perf_counter() - start)
    PREDICTIONS.labels(predicted_class=class_name).inc()
    return PredictionResponse(
        predicted_class=class_name, class_id=class_id, probabilities=probabilities
    )

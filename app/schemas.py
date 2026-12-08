from pydantic import BaseModel, Field


class IrisFeatures(BaseModel):
    """Признаки цветка (см), допустимые значения ограничены."""

    sepal_length: float = Field(gt=0, le=20, examples=[5.1])
    sepal_width: float = Field(gt=0, le=20, examples=[3.5])
    petal_length: float = Field(gt=0, le=20, examples=[1.4])
    petal_width: float = Field(gt=0, le=20, examples=[0.2])


class PredictionResponse(BaseModel):
    predicted_class: str
    class_id: int
    probabilities: dict[str, float]


class HealthResponse(BaseModel):
    status: str
    app_version: str
    model_loaded: bool


class ModelInfo(BaseModel):
    app_version: str
    algorithm: str
    accuracy: float
    trained_at: str
    features: list[str]
    classes: list[str]

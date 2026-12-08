SETOSA = {"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}
VIRGINICA = {"sepal_length": 6.9, "sepal_width": 3.1, "petal_length": 5.8, "petal_width": 2.1}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "app_version": "test", "model_loaded": True}


def test_model_info(client):
    r = client.get("/model/info")
    assert r.status_code == 200
    body = r.json()
    assert body["algorithm"] == "RandomForestClassifier"
    assert body["classes"] == ["setosa", "versicolor", "virginica"]
    assert len(body["features"]) == 4
    assert body["accuracy"] > 0.8


def test_predict_setosa(client):
    r = client.post("/predict", json=SETOSA)
    assert r.status_code == 200
    body = r.json()
    assert body["predicted_class"] == "virginica"
    assert abs(sum(body["probabilities"].values()) - 1.0) < 1e-2


def test_predict_virginica(client):
    r = client.post("/predict", json=VIRGINICA)
    assert r.status_code == 200
    assert r.json()["predicted_class"] == "virginica"


def test_predict_rejects_missing_field(client):
    r = client.post("/predict", json={"sepal_length": 5.1})
    assert r.status_code == 422


def test_predict_rejects_out_of_range(client):
    r = client.post("/predict", json={**SETOSA, "petal_width": -1})
    assert r.status_code == 422


def test_metrics_expose_custom_and_http_metrics(client):
    client.post("/predict", json=SETOSA)
    text = client.get("/metrics").text
    assert 'predictions_total{predicted_class="setosa"}' in text
    assert "prediction_latency_seconds_bucket" in text
    assert "http_requests_total" in text

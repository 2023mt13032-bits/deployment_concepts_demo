from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_home_page_works():
    response = client.get("/")
    assert response.status_code == 200
    assert "HIMS API is running" in response.json()["message"]


def test_high_risk_patient():
    response = client.post("/predict/readmission",
                           json={"age": 64, "previous_admissions": 2, "days_in_hospital": 10})
    assert response.status_code == 200
    assert response.json()["high_risk"] is True


def test_low_risk_patient():
    response = client.post("/predict/readmission",
                           json={"age": 35, "previous_admissions": 0, "days_in_hospital": 3})
    assert response.status_code == 200
    assert response.json()["high_risk"] is False


def test_risk_is_never_above_1():
    response = client.post("/predict/readmission",
                           json={"age": 120, "previous_admissions": 50, "days_in_hospital": 365})
    assert response.json()["readmission_risk"] <= 1


def test_impossible_age_is_rejected():
    response = client.post("/predict/readmission",
                           json={"age": 150, "previous_admissions": 0, "days_in_hospital": 3})
    assert response.status_code == 422



# Run these:
# pip install -r requirements.txt pytest httpx2
# pytest -v
# Concept: automated test. Each test is a small program that checks one promise the API makes.
# For example: "a risk score is never above 1", or "an age of 150 is refused". 
# TestClient acts like a pretend client, so no server needs to be running.
# We only test endpoints that don't need the database, which keeps the pipeline simple.
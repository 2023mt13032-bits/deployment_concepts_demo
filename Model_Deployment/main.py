import json
import logging
import time
from datetime import datetime

import joblib
from fastapi import FastAPI
from pydantic import BaseModel, Field

MODEL_VERSION = "1.0"
TRAINING_AVERAGE_AGE = 53.7          # printed by train_model.py
LOG_FILE = "predictions.log"         # one line per prediction

# ---------- Load the trained model once, when the app starts ----------
model = joblib.load("model.joblib")

# ---------- Logging: time, level, message ----------
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("hims")

app = FastAPI(title="HIMS Readmission Model")


class Patient(BaseModel):
    age: int = Field(ge=0, le=120)
    previous_admissions: int = Field(ge=0)
    days_in_hospital: int = Field(ge=1)


@app.get("/health")
def health():
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.post("/predict")
def predict(patient: Patient):
    start = time.time()
    features = [[patient.age, patient.previous_admissions, patient.days_in_hospital]]
    risk = round(float(model.predict_proba(features)[0][1]), 2)
    latency_ms = round((time.time() - start) * 1000, 1)

    # LOGGING: write down every prediction
    record = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "model_version": MODEL_VERSION,
        "age": patient.age,
        "previous_admissions": patient.previous_admissions,
        "days_in_hospital": patient.days_in_hospital,
        "risk": risk,
        "latency_ms": latency_ms,
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(record) + "\n")
    log.info(json.dumps(record))

    if patient.age > 90:
        log.warning(f"Unusual input: age {patient.age} is older than any patient in the training data")

    return {"readmission_risk": risk, "high_risk": risk >= 0.5, "model_version": MODEL_VERSION}


@app.get("/monitor")
def monitor():
    # MONITORING: read the log and summarise the last 50 predictions
    try:
        with open(LOG_FILE) as f:
            records = [json.loads(line) for line in f]
    except FileNotFoundError:
        return {"message": "No predictions yet"}

    recent = records[-50:]
    average_age = sum(r["age"] for r in recent) / len(recent)
    high_risk = sum(r["risk"] >= 0.5 for r in recent) / len(recent) * 100
    average_latency = sum(r["latency_ms"] for r in recent) / len(recent)
    drift = abs(average_age - TRAINING_AVERAGE_AGE) > 10

    return {
        "total_predictions": len(records),
        "last_50_predictions": {
            "average_age": round(average_age, 1),
            "training_average_age": TRAINING_AVERAGE_AGE,
            "high_risk_percent": round(high_risk, 1),
            "average_latency_ms": round(average_latency, 1),
        },
        "data_drift": "YES - patients look different from the training data!" if drift else "no",
    }
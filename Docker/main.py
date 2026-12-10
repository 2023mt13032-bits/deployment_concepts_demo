import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="HIMS API", description="A tiny Hospital Information Management System")

# Pretend database: patients kept in memory
patients = {
    1: {"patient_id": 1, "name": "Lakshmi Reddy", "age": 64, "ward": "Cardiology ICU", "status": "admitted"},
    2: {"patient_id": 2, "name": "Ravi Kumar", "age": 35, "ward": "Orthopaedics", "status": "admitted"},
}


class NewPatient(BaseModel):
    name: str
    age: int = Field(ge=0, le=120)
    ward: str


class StatusUpdate(BaseModel):
    status: str


class RiskInput(BaseModel):
    age: int = Field(ge=0, le=120)
    previous_admissions: int = Field(ge=0)
    days_in_hospital: int = Field(ge=1)


@app.get("/")
def home():
    hospital = os.getenv("HOSPITAL_NAME", "Demo Hospital")
    return {"message": f"HIMS API is running for {hospital}"}

# Concept: environment variable. 
# The hospital's name isn't written in the code. It's handed to the app from outside when it starts, and if nothing is given, it uses "Demo Hospital".
# Real passwords and database addresses are passed the same way, so they're never written into the code or the image.


@app.get("/patients")
def list_patients():
    return list(patients.values())


@app.get("/patients/{patient_id}")
def get_patient(patient_id: int):
    if patient_id not in patients:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patients[patient_id]


@app.post("/patients", status_code=201)
def admit_patient(patient: NewPatient):
    new_id = max(patients) + 1
    patients[new_id] = {"patient_id": new_id, **patient.model_dump(), "status": "admitted"}
    return patients[new_id]


@app.patch("/patients/{patient_id}")
def update_status(patient_id: int, update: StatusUpdate):
    if patient_id not in patients:
        raise HTTPException(status_code=404, detail="Patient not found")
    patients[patient_id]["status"] = update.status
    return patients[patient_id]


@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int):
    if patient_id not in patients:
        raise HTTPException(status_code=404, detail="Patient not found")
    del patients[patient_id]
    return {"message": f"Patient {patient_id} deleted"}


@app.post("/predict/readmission")
def predict_readmission(data: RiskInput):
    # A pretend model: a simple rule. Later we replace it with a real trained model.
    risk = 0.2 * data.previous_admissions + 0.003 * data.age + 0.01 * data.days_in_hospital
    risk = round(min(risk, 1.0), 2)
    return {"readmission_risk": risk, "high_risk": risk >= 0.5}


# the HIMS API works in our Codespace. The hospital's server might have a different Python version or missing libraries,
# which is the "works on my machine" problem. 
# Docker packs the API together with its own Python and libraries, like a sealed lunchbox, so it runs the same everywhere.


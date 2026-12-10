from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="HIMS API", description="A tiny Hospital Information Management System")

# Pretend database: patients kept in memory
patients = {
    1: {"patient_id": 1, "name": "Lakshmi Reddy", "age": 64, "ward": "Cardiology", "status": "admitted"},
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
    return {"message": "HIMS API is running"}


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


# to run : python -m uvicorn main1:app --reload --host 0.0.0.0 --port 8000

#concepts
# {patient_id} in the address picks one patient: /patients/1 is Lakshmi.
# The BaseModel classes are the rules for valid input. 
# For example, age must be between 0 and 120. 
# FastAPI checks every request against them before our code runs.
# HTTPException(status_code=404) sends back "not found" with the correct status code.

# 422 vs. 400: the notes mention 400 for a "bad request". 
# FastAPI uses 422 when the request arrives fine but the values are invalid. 
# Both mean the client sent something wrong.

# curl http://localhost:8000/patients/1

# the client is now a command-line program instead of a browser. 
# A doctor's mobile app or the billing system would ask in exactly the same way, without knowing how the server works inside.
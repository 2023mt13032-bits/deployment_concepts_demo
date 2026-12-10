import os

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI(title="HIMS API", description="A tiny Hospital Information Management System")


def db():
    """Open a connection to PostgreSQL. Rows come back as dictionaries."""
    return psycopg.connect(DATABASE_URL, row_factory=dict_row, autocommit=True)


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


@app.get("/patients")
def list_patients():
    with db() as conn:
        return conn.execute("SELECT * FROM patients ORDER BY patient_id").fetchall()


@app.get("/patients/{patient_id}")
def get_patient(patient_id: int):
    with db() as conn:
        patient = conn.execute("SELECT * FROM patients WHERE patient_id = %s", (patient_id,)).fetchone()
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@app.post("/patients", status_code=201)
def admit_patient(patient: NewPatient):
    with db() as conn:
        return conn.execute(
            "INSERT INTO patients (name, age, ward) VALUES (%s, %s, %s) RETURNING *",
            (patient.name, patient.age, patient.ward),
        ).fetchone()


@app.patch("/patients/{patient_id}")
def update_status(patient_id: int, update: StatusUpdate):
    with db() as conn:
        patient = conn.execute(
            "UPDATE patients SET status = %s WHERE patient_id = %s RETURNING *",
            (update.status, patient_id),
        ).fetchone()
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int):
    with db() as conn:
        deleted = conn.execute(
            "DELETE FROM patients WHERE patient_id = %s RETURNING patient_id", (patient_id,)
        ).fetchone()
    if deleted is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return {"message": f"Patient {patient_id} deleted"}


@app.post("/predict/readmission")
def predict_readmission(data: RiskInput):
    # A pretend model: a simple rule. Later we replace it with a real trained model.
    risk = 0.2 * data.previous_admissions + 0.003 * data.age + 0.01 * data.days_in_hospital
    risk = round(min(risk, 1.0), 2)
    return {"readmission_risk": risk, "high_risk": risk >= 0.5}


# Concept:
# the endpoints are exactly the same as previously used, so clients notice no difference. 
# Only the inside changed: each endpoint now runs a SQL statement instead of changing a dictionary. 
# The database address comes from the environment variable DATABASE_URL, not from the code.


# Create .env with DB_PASSWORD=hims_secret
# Concept: the password lives in one private file. .gitignore stops it being saved to GitHub,
# and .dockerignore already keeps it out of the image.
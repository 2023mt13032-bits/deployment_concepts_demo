-- Runs once, the first time the database starts (when its volume is empty)
CREATE TABLE patients (
    patient_id SERIAL PRIMARY KEY,
    name       TEXT NOT NULL,
    age        INT  NOT NULL,
    ward       TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'admitted'
);

INSERT INTO patients (name, age, ward) VALUES
    ('Lakshmi Reddy', 64, 'Cardiology'),
    ('Ravi Kumar', 35, 'Orthopaedics');
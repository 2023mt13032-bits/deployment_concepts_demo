# Run this ONCE. It trains a small readmission model and saves it as model.joblib.
# In a real hospital, a data scientist would hand you this file.
import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression

rng = np.random.default_rng(42)
patients = 1000

# Made-up past patients
age = rng.integers(18, 90, patients)
previous_admissions = rng.poisson(1, patients)
days_in_hospital = rng.integers(1, 15, patients)

# Made-up rule for who came back: older, more past admissions, longer stay = more likely
score = 0.03 * age + 0.8 * previous_admissions + 0.1 * days_in_hospital - 4
readmitted = (score + rng.normal(0, 1, patients) > 0).astype(int)

# Train the model
X = np.column_stack([age, previous_admissions, days_in_hospital])
model = LogisticRegression().fit(X, readmitted)

joblib.dump(model, "model.joblib")
print(f"Model saved to model.joblib. Accuracy on training data: {model.score(X, readmitted):.2f}")
print(f"Average age of training patients: {age.mean():.1f}")
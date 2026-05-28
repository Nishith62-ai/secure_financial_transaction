from fastapi import FastAPI
from pydantic import BaseModel
import pickle
import numpy as np

from fastapi.middleware.cors import CORSMiddleware
from database import init_db, insert_transaction, get_user_risk

# Initialize app
app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model
model = pickle.load(open("models/model.pkl", "rb"))

# Initialize database
init_db()

# Input schema
class InputData(BaseModel):
    user_id: int
    data: list


# Home route
@app.get("/")
def home():
    return {"message": "Fraud Detection API is running"}


# Prediction route
@app.post("/predict")
def predict(input_data: InputData):
    try:
        raw = input_data.data
        user_id = input_data.user_id

        if len(raw) != 13:
            return {"error": "Input must contain exactly 13 features"}

        # 🔥 Automatic user risk
        user_risk = get_user_risk(user_id)

        # Replace feature index 11 with computed risk
        raw[11] = user_risk

        arr = np.array(raw).reshape(1, -1)

        # Prediction probability
        proba = model.predict_proba(arr)[0][1]
        fraud = int(proba > 0.5)

        # Store transaction
        insert_transaction(user_id, raw[0], proba, fraud)

        return {
            "fraud": fraud,
            "risk_score": round(proba, 3),
            "user_risk": user_risk
        }

    except Exception as e:
        return {"error": str(e)}
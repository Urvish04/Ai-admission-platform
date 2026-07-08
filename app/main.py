from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import joblib
import pandas as pd
import os

# --- 1. App Configuration ---
app = FastAPI(
    title="AI Admission Prediction API",
    description="Predicts the probability of graduate admission based on academic stats.",
    version="1.0.0"
)

# --- NEW: The Front Door ---
@app.get("/")
def read_root():
    return {
        "message": "Welcome to the AI Admission Predictor API! The server is running perfectly.",
        "action": "Go to /docs to view the interactive dashboard."
    }

# --- 2. Load the Brain ---
# We load the model exactly once when the server boots up, holding it in memory for speed.
MODEL_PATH = os.path.join(os.path.dirname(__file__), '../models/admission_model.pkl')
try:
    model = joblib.load(MODEL_PATH)
except Exception as e:
    model = None
    print(f"CRITICAL WARNING: Model not found at {MODEL_PATH}. Error: {e}")

# --- 3. Input Validation Schema ---
# This ensures the API only accepts mathematically valid inputs.
class StudentData(BaseModel):
    gre_score: int = Field(..., ge=290, le=340, description="GRE Score (290-340)")
    toefl_score: int = Field(..., ge=92, le=120, description="TOEFL Score (92-120)")
    university_rating: int = Field(..., ge=1, le=5, description="University Rating (1-5)")
    sop: float = Field(..., ge=1.0, le=5.0, description="Statement of Purpose (1.0-5.0)")
    lor: float = Field(..., ge=1.0, le=5.0, description="Letter of Recommendation (1.0-5.0)")
    cgpa: float = Field(..., ge=6.8, le=10.0, description="Undergraduate CGPA (6.8-10.0)")
    research: int = Field(..., ge=0, le=1, description="Research Experience (0 or 1)")

# --- 4. The Prediction Endpoint ---
@app.post("/predict")
async def predict_admission(data: StudentData):
    if model is None:
        raise HTTPException(status_code=500, detail="Server Error: AI Model is offline.")

    # Convert the strict JSON input into the exact DataFrame format the model expects
    input_df = pd.DataFrame([[
        data.gre_score, 
        data.toefl_score, 
        data.university_rating, 
        data.sop, 
        data.lor, 
        data.cgpa, 
        data.research
    ]], columns=[
        'GRE Score', 'TOEFL Score', 'University Rating', 
        'SOP', 'LOR', 'CGPA', 'Research'
    ])
    
    try:
        # Predict and clip to strictly bind between 0% and 100%
        raw_prediction = model.predict(input_df)[0]
        final_probability = max(0.0, min(1.0, raw_prediction))
        
        return {
            "status": "success",
            "admission_chance": round(final_probability, 4)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction engine failed: {str(e)}")
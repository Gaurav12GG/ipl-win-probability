# app.py
from fastapi import FastAPI
from pydantic import BaseModel
import joblib, pandas as pd

app = FastAPI(title="IPL Win Probability API")
model = joblib.load('model.joblib')
columns = joblib.load('model_columns.pkl')

class MatchState(BaseModel):
    batting_team: str; bowling_team: str; city: str
    target: int; current_score: int; runs_left: int; balls_left: int; wickets_left: int
    crr: float; rrr: float; pressure: float; runs_last_30: float; wickets_last_30: float; runs_per_wicket: float

@app.post("/predict")
def predict(data: MatchState):
    df = pd.DataFrame([data.dict()])
    df = pd.get_dummies(df, columns=['batting_team','bowling_team','city'])
    df = df.reindex(columns=columns, fill_value=0)
    prob = model.predict_proba(df)[0][1]
    return {"win_probability": round(float(prob)*100, 2), "batting_team": data.batting_team}

@app.get("/")
def home(): return {"message": "IPL Win Prob API is running - Random Forest"}
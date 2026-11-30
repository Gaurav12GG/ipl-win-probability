# 🏏 IPL Live Win-Probability Engine

Predicts win probability ball-by-ball for IPL chases.

## 🚀 Live Demo
- Streamlit App: [Click Here - Deploy link daalna]
- API Docs: `http://127.0.0.1:8000/docs`

## 📊 Results
- **Best Model:** Random Forest
- **Accuracy:** 79.39% on unseen 2025-2026 seasons
- **Log Loss:** 0.4318 | **Brier Score:** 0.1389
- **Train:** 2009-2024 (122,787 balls) | **Test:** 2025-2026 (16,148 balls)

## ✨ Features
- Live Win Probability Gauge with team colors
- KPI Cards: Target, Current, Runs Needed, Balls Left, Wickets Left
- Live Win Prob Curve, What-If Simulator, Match Simulator
- FastAPI + Streamlit

## 🛠️ Tech Stack
Python, Pandas, Scikit-learn, Random Forest, FastAPI, Streamlit, Plotly

## ▶️ How to Run
```bash
pip install -r requirements.txt
uvicorn app:app --reload
streamlit run streamlit_app.py
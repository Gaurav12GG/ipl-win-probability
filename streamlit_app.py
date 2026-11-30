# streamlit_app.py - MODERN V2 - Fresh Full Code
import streamlit as st
import joblib, pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="IPL Win Probability", page_icon="🏏", layout="wide")

# --- CSS ---
st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%); color: white; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%); }
[data-testid="stSidebar"] * { color: white !important; }
.kpi-card { background: rgba(255,255,255,0.12); backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.2); border-radius: 16px; padding: 16px 12px; text-align: center; box-shadow: 0 8px 32px rgba(0,0,0,0.3); }
.kpi-label { font-size: 13px; color: #cbd5e1; margin-bottom: 4px; }
.kpi-value { font-size: 32px; font-weight: 800; color: white; }
.kpi-sub { font-size: 12px; color: #94a3b8; }
h1, h2, h3 { color: white !important; }
p, div { color: #e2e8f0; }
.stButton > button { background: linear-gradient(90deg, #ff512f, #f09819) !important; color: white !important; border: none !important; border-radius: 12px !important; padding: 12px 24px !important; font-weight: 700 !important; font-size: 16px !important; width: 100%; }
[data-testid="stSelectbox"] > div > div { background-color: #1a1a2e !important; color: white !important; border: 1px solid rgba(255,255,255,0.3) !important; }
[data-baseweb="popover"] { background-color: #1a1a2e !important; }
[data-baseweb="popover"] * { background-color: #1a1a2e !important; color: white !important; }
[data-baseweb="option"] { background-color: #1a1a2e !important; color: white !important; }
[data-baseweb="option"]:hover { background-color: #302b63 !important; color: white !important; }
[data-testid="stNumberInput"] input { background-color: #1a1a2e !important; color: white !important; }
[data-testid="stSlider"] label { color: white !important; }
</style>
""", unsafe_allow_html=True)

TEAM_COLORS = {
    "Chennai Super Kings": "#F9CD05",
    "Mumbai Indians": "#004BA0",
    "Royal Challengers Bengaluru": "#EC1C24",
    "Kolkata Knight Riders": "#9b59b6",
    "Delhi Capitals": "#0078BC",
    "Punjab Kings": "#DD1F2D",
    "Rajasthan Royals": "#EA1A85",
    "Sunrisers Hyderabad": "#F7A721",
    "Lucknow Super Giants": "#A72056",
    "Gujarat Titans": "#00b4d8",
}
TEAM_EMOJI = {
    "Chennai Super Kings": "🦁",
    "Mumbai Indians": "💙",
    "Royal Challengers Bengaluru": "🔥",
    "Kolkata Knight Riders": "💜",
    "Delhi Capitals": "🔵",
    "Punjab Kings": "👑",
    "Rajasthan Royals": "🌸",
    "Sunrisers Hyderabad": "🦅",
    "Lucknow Super Giants": "⚡",
    "Gujarat Titans": "🛡️",
}

@st.cache_resource
def load_model():
    return joblib.load('model.joblib'), joblib.load('model_columns.pkl')
model, columns = load_model()

st.markdown(f"""
<div style='text-align:center; padding: 20px 0 10px 0;'>
  <h1 style='font-size:48px; margin:0;'>🏏 IPL LIVE Win Probability Engine</h1>
  <p style='font-size:16px; color:#cbd5e1;'>Random Forest &nbsp;|&nbsp; Accuracy <b style='color:#2ecc71;'>79.4%</b> &nbsp;|&nbsp; Trained 2009-2024 &nbsp;|&nbsp; Tested 2025-2026</p>
  <div style='background:rgba(255,255,255,0.1); display:inline-block; padding:6px 18px; border-radius:20px; font-size:13px;'>Live - Dynamic - Portfolio Ready</div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("### Match Setup")
teams = list(TEAM_COLORS.keys())
cities = ['Mumbai','Chennai','Kolkata','Bangalore','Delhi','Hyderabad','Jaipur','Ahmedabad','Lucknow','Chandigarh']
batting = st.sidebar.selectbox("Batting Team (Chasing)", teams, index=5)
bowling = st.sidebar.selectbox("Bowling Team", [t for t in teams if t != batting], index=0)
city = st.sidebar.selectbox("City", cities, index=1)
target = st.sidebar.number_input("Target", 100, 300, 150)
current = st.sidebar.number_input("Current Score", 0, 300, 105)
wickets = st.sidebar.slider("Wickets Left", 0, 10, 8)
overs_done = st.sidebar.slider("Overs Done", 0.0, 20.0, 14.1, step=0.1)
runs_last_30 = st.sidebar.number_input("Runs Last 30 Balls", 0, 100, 40)
wickets_last_30 = st.sidebar.number_input("Wickets Last 30 Balls", 0, 10, 1)

balls_bowled = int(overs_done)*6 + int(round((overs_done % 1)*10))
balls_left = max(120 - balls_bowled, 1)
runs_left = max(target - current, 0)
crr = current*6/balls_bowled if balls_bowled>0 else 0
rrr = runs_left*6/balls_left if balls_left>0 else 0
pressure = rrr - crr
rpw = runs_left/wickets if wickets>0 else float(runs_left)
wickets_lost = 10 - wickets

def get_prob(batting, bowling, city, target, current, runs_left, balls_left, wickets, crr, rrr, pressure, runs_last_30, wickets_last_30, rpw):
    data = {'batting_team': batting, 'bowling_team': bowling, 'city': city, 'target': target, 'current_score': current, 'runs_left': runs_left, 'balls_left': balls_left, 'wickets_left': wickets, 'crr': crr, 'rrr': rrr, 'pressure': pressure, 'runs_last_30': runs_last_30, 'wickets_last_30': wickets_last_30, 'runs_per_wicket': rpw}
    df = pd.DataFrame([data])
    df = pd.get_dummies(df, columns=['batting_team','bowling_team','city'])
    df = df.reindex(columns=columns, fill_value=0)
    return model.predict_proba(df)[0][1]*100

prob = get_prob(batting, bowling, city, target, current, runs_left, balls_left, wickets, crr, rrr, pressure, runs_last_30, wickets_last_30, rpw)

st.markdown(f"""
<div style='display:flex; gap:12px; margin: 16px 0;'>
  <div class='kpi-card' style='flex:1; border-top: 4px solid #f09819;'><div class='kpi-label'>TARGET</div><div class='kpi-value'>{target}</div><div class='kpi-sub'>to win</div></div>
  <div class='kpi-card' style='flex:1; border-top: 4px solid #2ecc71;'><div class='kpi-label'>CURRENT</div><div class='kpi-value'>{current}/{wickets_lost}</div><div class='kpi-sub'>{overs_done} overs</div></div>
  <div class='kpi-card' style='flex:1; border-top: 4px solid #ff4d4d;'><div class='kpi-label'>RUNS NEEDED</div><div class='kpi-value'>{runs_left}</div><div class='kpi-sub'>off {balls_left} balls</div></div>
  <div class='kpi-card' style='flex:1; border-top: 4px solid #00b4d8;'><div class='kpi-label'>BALLS LEFT</div><div class='kpi-value'>{balls_left}</div><div class='kpi-sub'>{balls_left/6:.1f} overs left</div></div>
  <div class='kpi-card' style='flex:1; border-top: 4px solid #9b59b6;'><div class='kpi-label'>WICKETS LEFT</div><div class='kpi-value'>{wickets}</div><div class='kpi-sub'>{rpw:.1f} runs / wicket</div></div>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([1.2, 1])
with left:
    st.markdown(f"### {TEAM_EMOJI.get(batting,'')} {batting} Win Probability")
    fig = go.Figure(go.Indicator(mode="gauge+number", value=prob, number={'suffix': "%", 'font': {'size': 52, 'color': "white"}}, gauge={'axis': {'range': [0, 100], 'tickcolor': "white"}, 'bar': {'color': TEAM_COLORS[batting]}, 'bgcolor': "rgba(255,255,255,0.1)", 'steps': [{'range': [0, 30], 'color': "#ff4d4d"}, {'range': [30, 60], 'color': "#ffcc00"}, {'range': [60, 100], 'color': "#2ecc71"}], 'threshold': {'line': {'color': "white", 'width': 4}, 'thickness': 0.8, 'value': prob}}))
    fig.update_layout(height=340, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="white"))
    st.plotly_chart(fig, use_container_width=True)
    if prob > 65:
        st.success(f"{batting} STRONG favourites - {prob:.1f}%")
    elif prob > 50:
        st.info(f"{batting} slightly ahead - {prob:.1f}%")
    elif prob > 35:
        st.warning(f"Tight match - {batting} {prob:.1f}% | {bowling} {100-prob:.1f}%")
    else:
        st.error(f"{bowling} favourites - {batting} only {prob:.1f}%")

with right:
    st.markdown("### Match Stats")
    st.markdown(f"<div style='background:rgba(255,255,255,0.08); padding:16px; border-radius:16px;'><p><b>CRR:</b> {crr:.2f} | <b>RRR:</b> {rrr:.2f}</p><p><b>Pressure:</b> {pressure:.2f} {'High' if pressure>2 else 'Control' if pressure<0 else 'Even'}</p><p><b>Runs per Wicket:</b> {rpw:.1f}</p><p><b>City:</b> {city} | <b>vs</b> {bowling}</p></div>", unsafe_allow_html=True)
    st.markdown("**Momentum - Last 30 Balls**")
    mom = min(runs_last_30 / 45 * 100, 100)
    st.progress(int(mom))
    st.write(f"{runs_last_30} runs, {wickets_last_30} wickets - {'Hot!' if runs_last_30>45 else 'Cold' if runs_last_30<30 else 'Average'}")
    st.markdown("**What-If?**")
    what_if = st.slider("If next over gives how many runs?", 0, 30, 12)
    new_current = current + what_if
    new_balls_left = max(balls_left - 6, 1)
    new_runs_left = max(target - new_current, 0)
    new_balls_bowled = 120 - new_balls_left
    new_crr = new_current*6/new_balls_bowled if new_balls_bowled>0 else 0
    new_rrr = new_runs_left*6/new_balls_left
    new_prob = get_prob(batting, bowling, city, target, new_current, new_runs_left, new_balls_left, wickets, new_crr, new_rrr, new_rrr-new_crr, runs_last_30, wickets_last_30, rpw)
    st.write(f"After next over ({what_if} runs): **{new_prob:.1f}%** {'Up!' if new_prob>prob else 'Down!'}")

st.markdown("---")
st.markdown("### Live Win Probability Curve")
if st.button("Generate Live Curve", type="primary"):
    probs, balls_range = [], list(range(120, 0, -6))
    for b_left in balls_range:
        b_bowled = 120 - b_left
        est_score = int(crr * b_bowled / 6) if crr>0 else 0
        est_runs_left = max(target - est_score, 0)
        est_crr = est_score*6/b_bowled if b_bowled>0 else 0
        est_rrr = est_runs_left*6/b_left if b_left>0 else 0
        p = get_prob(batting, bowling, city, target, est_score, est_runs_left, b_left, wickets, est_crr, est_rrr, est_rrr-est_crr, runs_last_30, wickets_last_30, rpw)
        probs.append(p)
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=[120-b for b in balls_range], y=probs, mode='lines+markers', name='Win Prob %', line=dict(color=TEAM_COLORS[batting], width=3)))
    fig2.add_trace(go.Scatter(x=[balls_bowled], y=[prob], mode='markers', marker=dict(size=16, color='red'), name='You Are Here'))
    fig2.update_layout(title=f"{batting} Chase Curve | Target {target}", xaxis_title="Balls Bowled", yaxis_title="Win Prob %", yaxis_range=[0,100], paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,0.05)", font=dict(color="white"))
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("### Simulate Remaining Match")
if st.button("Simulate Rest of Match"):
    sim_score, sim_wickets = current, wickets
    np.random.seed(42)
    for i in range(balls_left):
        wicket_prob = 0.04 + max(pressure,0)*0.01
        if np.random.random() < wicket_prob and sim_wickets>0:
            sim_wickets -= 1
        else:
            sim_score += np.random.choice([0,1,1,2,1,4,0,1,6,1,2], p=[0.25,0.25,0.08,0.02,0.15,0.1,0.05,0.05,0.03,0.01,0.01])
        if sim_score >= target or sim_wickets==0:
            break
    if sim_score >= target:
        st.success(f"SIMULATION: {batting} WIN by {sim_wickets} wickets! Score: {sim_score}/{10-sim_wickets}")
    else:
        st.error(f"SIMULATION: {batting} LOSE by {target-1-sim_score} runs. Score: {sim_score}/{10-sim_wickets} (Target {target})")

st.markdown("<p style='text-align:center; color:#94a3b8; margin-top:20px;'>Built with Random Forest | Data: IPL 2008-2026 | Made for Portfolio + Internships</p>", unsafe_allow_html=True)

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pymongo import MongoClient

st.markdown("<h2>HR Analytics Dashboard</h2>", unsafe_allow_html=True)

st.markdown("""
<style>
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }

    .main {
        background-color: #0f172a;
    }

    h1, h2, h3 {
        font-weight: 600;
        letter-spacing: 0.5px;
    }

    div.stButton > button {
        border-radius: 8px;
        background: linear-gradient(90deg, #2563eb, #1d4ed8);
        color: white;
        font-weight: 500;
        padding: 0.5rem 1rem;
    }

    div.stButton > button:hover {
        background: linear-gradient(90deg, #1d4ed8, #1e40af);
    }

    .card {
        padding: 1.2rem;
        border-radius: 12px;
        background: #1e293b;
        box-shadow: 0px 4px 20px rgba(0,0,0,0.3);
        margin-bottom: 1rem;
    }

    .metric-card {
        background: #1e293b;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }

</style>
""", unsafe_allow_html=True)


client = MongoClient( "mongodb+srv://madeshaiml24_db_user:TestPass123@cluster0.xxlnbfa.mongodb.net/task_optimizer?retryWrites=true&w=majority")
db = client["task_optimizer"]

data = list(db.emotion_logs.find({}, {"_id": 0}))



st.markdown("""
<style>
    [data-testid="stSidebar"] {display: none;}
</style>
""", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.warning("Please login first")
    st.stop()

if st.session_state["role"] != "hr":
    st.error("Unauthorized Access")
    st.stop()

col1, col2 = st.columns([8,2])
with col2:
    if st.button("Profile"):
        st.switch_page("pages/profile.py")

col1, col2 = st.columns([8,2])
with col2:
    if st.button("Logout"):
        st.session_state.clear()
        st.switch_page("login.py")


if len(data) == 0:
    st.warning("No emotion data available yet. Please run analysis first.")
    st.stop()

df = pd.DataFrame(data)

if "final_emotion" not in df.columns:
    st.error("final_emotion field not found in database records")
    st.stop()


# ---------------- BURNOUT RISK DETECTION ----------------

burnout_risk = (
    df[df["final_emotion"] == "Stressed"]
    .groupby("username")
    .size()
)

high_risk = burnout_risk[burnout_risk >= 3]

st.markdown("### 🚨 Burnout Risk Monitoring")

if not high_risk.empty:
    st.error("⚠ Burnout Risk Detected!")

    for user, count in high_risk.items():
        st.write(f"{user} → {count} stress records")

else:
    st.success("No burnout risk detected")

st.markdown("### 📊 Emotion Distribution")
emotion_counts = df["final_emotion"].value_counts()
st.bar_chart(emotion_counts)

st.subheader("Burnout Risk Trend")

df["date"] = pd.to_datetime(df["time"]).dt.date
stress_df = df[df["final_emotion"] == "Stressed"]

if len(stress_df) == 0:
    st.info("No stress records yet")
else:
    burnout = stress_df.groupby("date").size()
    fig, ax = plt.subplots()
    ax.plot(burnout.index, burnout.values, marker="o")
    ax.set_xlabel("Date")
    ax.set_ylabel("Stress Count")
    ax.set_title("Burnout Risk Over Time")
    st.pyplot(fig)


st.subheader("Filter by Employee")

df = pd.DataFrame(data)

st.selectbox("Filter by User", df["username"].unique())


st.subheader("📊 Key Performance Indicators")
col1, col2, col3 = st.columns(3)

total_records = len(df)
unique_employees = df["employee_id"].nunique()
stress_count = len(df[df["final_emotion"] == "Stressed"])

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class='metric-card'>
        <h3>Total Records</h3>
        <h2>{total_records}</h2>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class='metric-card'>
        <h3>Employees</h3>
        <h2>{unique_employees}</h2>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class='metric-card'>
        <h3>Stress Cases</h3>
        <h2>{stress_count}</h2>
    </div>
    """, unsafe_allow_html=True)
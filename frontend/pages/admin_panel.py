import streamlit as st
from pymongo import MongoClient

st.set_page_config(page_title="Admin Panel", layout="wide")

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




# Hide Sidebar
st.markdown("""
<style>
[data-testid="stSidebar"] {display: none;}
</style>
""", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.warning("Login required")
    st.stop()

if st.session_state["role"] != "admin":
    st.error("Unauthorized Access")
    st.stop()

st.title("Admin Management Panel")

client = MongoClient("mongodb+srv://madeshaiml24_db_user:TestPass123@cluster0.xxlnbfa.mongodb.net/task_optimizer?retryWrites=true&w=majority")
db = client["task_optimizer"]

users = list(db.users.find({}, {"_id": 0}))

st.subheader("All Registered Users")
st.dataframe(users)

col1, col2 = st.columns([8,2])
with col2:
    if st.button("Logout"):
        st.session_state.clear()
        st.switch_page("login.py")
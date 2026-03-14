import streamlit as st
import requests

st.set_page_config(page_title="Login", layout="centered")

# Hide sidebar
st.markdown("""
<style>
[data-testid="stSidebar"] {display:none;}
</style>
""", unsafe_allow_html=True)

st.title("AI Task Optimizer")
st.markdown("### Secure Login Portal")

# Auto redirect if remembered
if "logged_in" in st.session_state and st.session_state.get("remember_me"):
    role = st.session_state["role"]

    if role == "employee":
        st.switch_page("pages/employee_app.py")
    elif role == "hr":
        st.switch_page("pages/hr_dashboard.py")
    elif role == "admin":
        st.switch_page("pages/admin_panel.py")

# ---------------- FORM ----------------

option = st.selectbox("Select Action", ["Login", "Register"])

username = st.text_input("Username")
password = st.text_input("Password", type="password")

# Only needed for registration
role = None
employee_id = None
name = None

if option == "Register":
    role = st.selectbox("Role", ["employee", "hr", "admin"])

    # Only employee needs employee_id & name
    if role == "employee":
        employee_id = st.text_input("Employee ID")
        name = st.text_input("Full Name")

remember = st.checkbox("Remember Me")

if st.button(option):

    # ---------------- REGISTER ----------------
    if option == "Register":

        payload = {
            "username": username,
            "password": password,
            "role": role
        }

        if role == "employee":
            payload["employee_id"] = employee_id
            payload["name"] = name

        response = requests.post(
            "http://127.0.0.1:5000/register",
            json=payload
        )

        if response.status_code == 200:
            st.success("Registered successfully")
        else:
            st.error(response.text)

    # ---------------- LOGIN ----------------
    else:

        response = requests.post(
            "http://127.0.0.1:5000/login",
            json={
                "username": username,
                "password": password
            }
        )

        if response.status_code == 200:

            res = response.json()

            # Save session
            st.session_state["token"] = res["token"]
            st.session_state["logged_in"] = True
            st.session_state["role"] = res["role"]
            st.session_state["username"] = username

            st.session_state["remember_me"] = remember

            st.success("Login successful")

            # Redirect based on role
            if res["role"] == "employee":
                st.switch_page("pages/employee_app.py")

            elif res["role"] == "hr":
                st.switch_page("pages/hr_dashboard.py")

            elif res["role"] == "admin":
                st.switch_page("pages/admin_panel.py")

        else:
            st.error("Invalid credentials")

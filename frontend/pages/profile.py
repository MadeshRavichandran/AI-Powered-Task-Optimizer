import streamlit as st
import requests
import io

st.set_page_config(page_title="Profile", layout="centered")

# ---------------- Hide Sidebar ----------------
st.markdown("""
<style>
[data-testid="stSidebar"] {display:none;}
</style>
""", unsafe_allow_html=True)

# ---------------- SaaS Styling ----------------
st.markdown("""
<style>
.profile-card {
    background-color: #1e293b;
    padding: 25px;
    border-radius: 16px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.3);
    color: white;
    margin-bottom: 25px;
}
.profile-name {
    font-size: 24px;
    font-weight: 600;
}
.profile-role {
    font-size: 14px;
    color: #94a3b8;
    margin-top: 5px;
}
.profile-id {
    margin-top: 10px;
    font-size: 13px;
    color: #cbd5e1;
}
.stat-box {
    background-color: #0f172a;
    padding: 20px;
    border-radius: 12px;
    text-align: center;
    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
}
.stat-title {
    font-size: 14px;
    color: #94a3b8;
}
.stat-value {
    font-size: 26px;
    font-weight: 600;
    margin-top: 5px;
}
</style>
""", unsafe_allow_html=True)

st.title("User Profile")

# ---------------- Auth Check ----------------
if "logged_in" not in st.session_state:
    st.warning("Please login first")
    st.stop()

headers = {
    "Authorization": f"Bearer {st.session_state['token']}"
}

response = requests.get(
    "http://127.0.0.1:5000/profile",
    headers=headers
)

if response.status_code != 200:
    st.error("Failed to load profile.")
    st.write(response.status_code)
    st.write(response.text)
    st.stop()


data = response.json()
user = data["user"]
stats = data["stats"]

# ---------------- Avatar Display ----------------
# Fetch avatar with JWT
avatar_response = requests.get(
    "http://127.0.0.1:5000/get_avatar",
    headers=headers
)

if avatar_response.status_code == 200 and avatar_response.content:
    try:
        st.image(avatar_response.content, width=120)
    except Exception:
        st.warning("Avatar file is corrupted.")
else:
    st.image("https://via.placeholder.com/120?text=No+Avatar", width=120)


# ---------------- Profile Card ----------------
st.markdown(f"""
<div class="profile-card">
    <div class="profile-name">👤 {user.get('name', user['username'])}</div>
    <div class="profile-role">{user['role'].upper()}</div>
    <div class="profile-id">
        Employee ID: {user.get('employee_id', 'N/A')}<br>
        Username: {user['username']}<br>
        Email: {user.get('email', 'N/A')}<br>
        Joined: {user['created_at']}
    </div>
</div>
""", unsafe_allow_html=True)

# ---------------- Avatar Upload ----------------
st.markdown("### 🖼 Upload Avatar")

avatar = st.file_uploader("Upload Avatar", type=["png", "jpg", "jpeg"])

if avatar:
    upload_response = requests.post(
        "http://127.0.0.1:5000/upload_avatar",
        headers=headers,
        files={"avatar": avatar}
    )

    if upload_response.status_code == 200:
        st.success("Avatar uploaded successfully")
    else:
        st.error("Upload failed")

# ---------------- Edit Profile ----------------
st.markdown("### ✏ Edit Profile")

new_name = st.text_input("Update Name", value=user.get("name", ""))
new_email = st.text_input("Update Email", value=user.get("email", ""))

if st.button("Save Changes"):
    update_response = requests.put(
        "http://127.0.0.1:5000/update_profile",
        headers=headers,
        json={
            "name": new_name,
            "email": new_email
        }
    )

    if update_response.status_code == 200:
        st.success("Profile updated. Please verify email.")
    else:
        st.error("Update failed")

# ---------------- Email Verification ----------------
if not user.get("email_verified", False):
    if st.button("Verify Email"):
        verify_response = requests.post(
            "http://127.0.0.1:5000/verify_email",
            headers=headers
        )

        if verify_response.status_code == 200:
            st.success("Email Verified")
        else:
            st.error("Verification failed")

# ---------------- Download Report ----------------
st.markdown("### 📄 Download Personal Report")

if st.button("Generate Report"):
    report_response = requests.get(
        "http://127.0.0.1:5000/download_report",
        headers=headers
    )

    if report_response.status_code == 200:
        st.download_button(
            label="Click to Download",
            data=report_response.content,
            file_name="emotion_report.pdf",
            mime="application/pdf"
        )
    else:
        st.error("Failed to generate report")

# ---------------- Stats Section ----------------
st.markdown("### 📊 Activity Overview")

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"""
    <div class="stat-box">
        <div class="stat-title">Total Analyses</div>
        <div class="stat-value">{stats.get('total_analyses', 0)}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="stat-box">
        <div class="stat-title">Stress Count</div>
        <div class="stat-value">{stats.get('stress_count', 0)}</div>
    </div>
    """, unsafe_allow_html=True)

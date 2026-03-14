import streamlit as st
import requests
import sounddevice as sd
from scipy.io.wavfile import write
import os

# MUST be first Streamlit command
st.set_page_config(page_title="AI Task Optimizer", layout="centered")

# ---------------- SaaS Styling ----------------
st.markdown("""
<style>
    html, body, [class*="css"] {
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
</style>
""", unsafe_allow_html=True)

# Hide sidebar
st.markdown("""
<style>
[data-testid="stSidebar"] {display: none;}
</style>
""", unsafe_allow_html=True)

st.title("AI-Powered Task Optimizer")
st.markdown("<h2>Employee Emotion Analysis</h2>", unsafe_allow_html=True)

# ---------------- AUTH CHECK ----------------
if "logged_in" not in st.session_state:
    st.warning("Please login first")
    st.stop()

if st.session_state["role"] != "employee":
    st.error("Unauthorized Access")
    st.stop()
    
col1, col2 = st.columns([8,2])
with col2:
    if st.button("Profile"):
        st.switch_page("pages/profile.py")

# ---------------- LOGOUT ----------------
col1, col2 = st.columns([8, 2])
with col2:
    if st.button("Logout"):
        st.session_state.clear()
        st.switch_page("login.py")

# ---------------- INPUTS ----------------
#emp_id = st.text_input("Employee ID")
#name = st.text_input("Name")
#role = st.text_input("Role")
text = st.text_area("How are you feeling today?")

# ---------------- FACE CAPTURE ----------------
st.subheader("Live Face Preview")
face_file = st.camera_input("Capture Face")
face_image_path = os.path.abspath("temp_face.jpg")

if face_file:
    with open(face_image_path, "wb") as f:
        f.write(face_file.getbuffer())
    st.success("Face captured")

# ---------------- VOICE CAPTURE ----------------
st.subheader("Voice Capture")
audio_path = os.path.abspath("temp_voice.wav")

if st.button("Record Voice"):
    fs = 44100
    duration = 3
    st.info("Recording...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()
    write(audio_path, fs, audio)
    st.success("Voice recorded")

# ---------------- ANALYZE ----------------
if st.button("Analyze"):

    if not os.path.exists(face_image_path) or not os.path.exists(audio_path):
        st.error("Capture face and voice first")

    else:
        headers = {
            "Authorization": f"Bearer {st.session_state['token']}"
        }

        try:
            with st.spinner("AI engine processing multi-modal emotion signals..."):
                response = requests.post(
                    "http://127.0.0.1:5000/analyze",
                    json={
                        #"employee_id": emp_id,
                        #"name": name,
                        #"role": role,
                        "text": text,
                        "face_image": face_image_path,
                        "audio_path": audio_path
                    },
                    headers=headers
                )

            if response.status_code == 200:
                res = response.json()

                st.success(f"Final Emotion: {res['Final Emotion']}")
                st.info(f"Recommended Task: {res['Recommended Task']}")

                st.subheader("Confidence Scores")

                st.write(f"Text Confidence: {res['confidence']['text']:.2f}")
                st.progress(res["confidence"]["text"])

                st.write(f"Face Confidence: {res['confidence']['face']:.2f}")
                st.progress(res["confidence"]["face"])

                st.write(f"Speech Confidence: {res['confidence']['speech']:.2f}")
                st.progress(res["confidence"]["speech"])

            elif response.status_code == 401:
                st.error("Session expired. Please login again.")
                st.session_state.clear()
                st.switch_page("login.py")

            else:
                st.error("Backend Error:")
                st.text(response.text)

        except Exception as e:
            st.error(f"Connection error: {e}")

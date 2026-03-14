from flask import Flask, request, jsonify,send_file
import cv2

from models.text_emotion import detect_text_emotion
from models.face_emotion import detect_face_emotion
from models.speech_emotion import detect_speech_emotion
from models.emotion_fusion import fuse_emotions
from models.task_recommender import recommend_task
from models.burnout_detector import detect_burnout

from database.db import (
    create_employee,
    log_emotion,
    get_history,
    register_user,
    login_user,
    users_collection, logs_collection
)

from utils.alert_system import send_alert
from utils.email_alert import send_hr_email

# 🔐 JWT Imports
from flask_jwt_extended import (
    JWTManager,
    get_jwt,
    create_access_token,
    jwt_required,
    get_jwt_identity
)

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Table
from reportlab.platypus import TableStyle
import io


app = Flask(__name__)

# 🔐 JWT Configuration
app.config["JWT_SECRET_KEY"] = "this_is_a_super_secure_key_for_ai_project_2026"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600  # 1 hour
jwt = JWTManager(app)



# ---------------- REGISTER ----------------
@app.route("/register", methods=["POST"])
def register():
    data = request.json
    success = register_user(
        data["username"],
        data["password"],
        data["role"],
        data.get("employee_id"),
        data.get("name")
)


    if success:
        return jsonify({"message": "Registered successfully"})
    else:
        return jsonify({"error": "User already exists"}), 400


# ---------------- LOGIN (JWT TOKEN) ----------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json

    user = login_user(
        data["username"],
        data["password"]
    )

    if user:
        # 🔐 Create JWT Token
        access_token = create_access_token(
    identity=user["username"],
    additional_claims={"role": user["role"]}
)

        return jsonify({
            "message": "Login successful",
            "role": user["role"],
            "token": access_token
        })
    else:
        return jsonify({"error": "Invalid credentials"}), 401

@app.route("/profile", methods=["GET"])
@jwt_required()
def get_profile():
    username = get_jwt_identity()

    user = users_collection.find_one(
        {"username": username},
        {"_id": 0, "password": 0}
    )

    if not user:
        return jsonify({"error": "User not found"}), 404

    # 🔥 REMOVE avatar from JSON response
    if "avatar" in user:
        del user["avatar"]

    # Convert datetime
    if "created_at" in user:
        user["created_at"] = str(user["created_at"])

    total_logs = logs_collection.count_documents({"username": username})
    stress_count = logs_collection.count_documents({
        "username": username,
        "final_emotion": "Stressed"
    })

    return jsonify({
        "user": user,
        "stats": {
            "total_analyses": total_logs,
            "stress_count": stress_count
        }
    })


@app.route("/upload_avatar", methods=["POST"])
@jwt_required()
def upload_avatar():
    username = get_jwt_identity()
    file = request.files.get("avatar")

    if not file:
        return jsonify({"error": "No file uploaded"}), 400

    users_collection.update_one(
        {"username": username},
        {"$set": {
            "avatar": file.read(),
            "avatar_type": file.content_type
        }}
    )

    return jsonify({"message": "Avatar uploaded successfully"})

@app.route("/get_avatar", methods=["GET"])
@jwt_required()
def get_avatar():
    username = get_jwt_identity()

    user = users_collection.find_one({"username": username})

    if not user or "avatar" not in user:
        return jsonify({"error": "No avatar found"}), 404

    return send_file(
        io.BytesIO(user["avatar"]),
        mimetype=user.get("avatar_type", "image/jpeg")
    )

@app.route("/update_profile", methods=["PUT"])
@jwt_required()
def update_profile():
    username = get_jwt_identity()
    data = request.json

    update_fields = {
        "name": data.get("name"),
        "email": data.get("email"),
        "email_verified": False  # reset verification on change
    }

    users_collection.update_one(
        {"username": username},
        {"$set": update_fields}
    )

    return jsonify({"message": "Profile updated"})


@app.route("/verify_email", methods=["POST"])
@jwt_required()
def verify_email():
    username = get_jwt_identity()

    users_collection.update_one(
        {"username": username},
        {"$set": {"email_verified": True}}
    )

    return jsonify({"message": "Email verified successfully"})


@app.route("/download_report", methods=["GET"])
@jwt_required()
def download_report():
    username = get_jwt_identity()

    logs = list(logs_collection.find(
        {"username": username},
        {"_id": 0}
    ))

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []

    styles = getSampleStyleSheet()
    elements.append(Paragraph("Personal Emotion Report", styles["Title"]))
    elements.append(Spacer(1, 12))

    data = [["Emotion", "Timestamp"]]

    for log in logs:
        data.append([
            log["final_emotion"],
            str(log["time"])
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('GRID', (0,0), (-1,-1), 1, colors.black)
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)

    return buffer.getvalue(), 200, {
        "Content-Type": "application/pdf",
        "Content-Disposition": "attachment; filename=emotion_report.pdf"
    }


# ---------------- ANALYZE (PROTECTED ROUTE) ----------------
@app.route("/analyze", methods=["POST"])
@jwt_required()
def analyze():
    try:
        # 🔐 Get user identity from token
        username = get_jwt_identity()
        claims = get_jwt()
        user_role = claims["role"]
        
        if user_role != "employee":
            return jsonify({"error": "Unauthorized"}), 403
        

        data = request.json

        user = users_collection.find_one({"username": username})

        emp_id = user["employee_id"]
        name = user["name"]
        emp_role = user_role
        text = data["text"]
        face_image = data["face_image"]
        audio_path = data["audio_path"]

        create_employee(emp_id, name, emp_role)

        # ---------- TEXT ----------
        text_e, text_c = detect_text_emotion(text)
        text_c = float(text_c)
        
        # ---------- FACE ----------
        frame = cv2.imread(face_image)
        face_e, face_c = detect_face_emotion(frame)
        face_c = float(face_c)
        
        # ---------- SPEECH ----------
        speech_e, speech_c = detect_speech_emotion(audio_path)
        speech_c = float(speech_c)
        
        # ---------- FUSION ----------
        final_emotion = fuse_emotions([
            (text_e, text_c),
            (face_e, face_c),
            (speech_e, speech_c)
])
        
        print("TEXT:", text_e, text_c)
        print("FACE:", face_e, face_c)
        print("SPEECH:", speech_e, speech_c)

        # ---------- LOG ----------
        log_emotion(
            username,
            emp_id,
            {
                "text": {"emotion": text_e, "confidence": text_c},
                "face": {"emotion": face_e, "confidence": face_c},
                "speech": {"emotion": speech_e, "confidence": speech_c}
            },
            final_emotion
            )


        # ---------- BURNOUT ----------
        history = get_history(emp_id)
        if detect_burnout(history):
            stress_count = history.count("Stressed")
            send_alert(emp_id)
            send_hr_email(emp_id, stress_count)
            print("HISTORY:", history)
            print("BURNOUT RESULT:", detect_burnout(history))

        return jsonify({
            "Final Emotion": final_emotion,
            "Recommended Task": recommend_task(final_emotion),
            "confidence": {
                "text": text_c,
                "face": face_c,
                "speech": speech_c
            },
            "analyzed_by": username
        })

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": str(e)}), 500


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=False)

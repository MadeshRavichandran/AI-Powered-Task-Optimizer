from pymongo import MongoClient
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

MONGO_URI = "mongodb+srv://madeshaiml24_db_user:TestPass123@cluster0.xxlnbfa.mongodb.net/task_optimizer?retryWrites=true&w=majority"

client = MongoClient(MONGO_URI)
db = client["task_optimizer"]

# Collections
employees_collection = db["employees"]
logs_collection = db["emotion_logs"]
users_collection = db["users"]

# ---------------- USER MANAGEMENT ----------------

def register_user(username, password, role, employee_id=None, name=None, email=None):

    if users_collection.find_one({"username": username}):
        return False

    users_collection.insert_one({
        "username": username,
        "password": generate_password_hash(password),
        "role": role,
        "employee_id": employee_id,
        "name": name,
        "email": email,
        "email_verified": False,
        "avatar": None,
        "created_at": datetime.now()
    })

    return True


def login_user(username, password):
    user = users_collection.find_one({"username": username})
    
    if user and check_password_hash(user["password"], password):
        return user
    
    return None


# ---------------- EMPLOYEE DATA ----------------

def create_employee(emp_id, name, role):
    if not employees_collection.find_one({"employee_id": emp_id}):
        employees_collection.insert_one({
            "employee_id": emp_id,
            "name": name,
            "role": role,
            "created_at": datetime.now()
        })


# ---------------- EMOTION LOGGING ----------------

def log_emotion(username, emp_id, emotions, final_emotion):
    logs_collection.insert_one({
        "username": username,
        "employee_id": emp_id,
        "emotions": emotions,
        "final_emotion": final_emotion,
        "time": datetime.now()
    })




def get_history(emp_id):
    return [
        x["final_emotion"]
        for x in logs_collection.find({"employee_id": emp_id})
    ]

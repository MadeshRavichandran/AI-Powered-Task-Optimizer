# AI-Powered Task Optimizer

An intelligent workforce management system that analyzes employee emotions using **multimodal AI (Text, Face, and Speech)** and recommends suitable tasks while detecting potential **burnout risks**. The system provides **real-time analytics for HR** through an interactive dashboard and automated alerts.

---

# Project Overview

The AI-Powered Task Optimizer improves workplace productivity and employee well-being by monitoring emotional states using multiple AI models.

The system collects employee inputs such as:

- Text feedback
- Facial expressions
- Voice recordings

These inputs are analyzed using machine learning models, and a **fusion engine** determines the final emotional state. Based on the detected emotion, the system:

- Recommends suitable tasks
- Detects burnout risk
- Alerts HR if necessary
- Stores records in MongoDB
- Displays insights in an HR analytics dashboard

---

# Key Features

- Multimodal Emotion Detection (Text, Face, Speech)
- Emotion Fusion Engine
- AI-Based Task Recommendation
- Burnout Risk Detection
- HR Email Alert System
- Employee Dashboard
- HR Analytics Dashboard
- JWT-Based Authentication
- Role-Based Access Control (Employee / HR / Admin)
- Profile Management (Avatar, Email, Profile Update)
- PDF Emotion Report Generation
- MongoDB Atlas Integration

---

# System Architecture

```
User Input
   ↓
Text / Face / Voice Data
   ↓
Emotion Detection Models
   ↓
Emotion Fusion Engine
   ↓
Final Emotion Result
   ↓
Task Recommendation
   ↓
Emotion Logs Stored (MongoDB)
   ↓
Burnout Detection
   ↓
HR Alert System
   ↓
HR Dashboard Analytics
```

---

# Tech Stack

## Programming Language
- Python

## Backend
- Flask

## Frontend
- Streamlit

## Database
- MongoDB Atlas

## Machine Learning Libraries
- TensorFlow / Keras
- OpenCV
- Librosa
- TextBlob
- NumPy
- Scikit-learn

## Security
- JWT Authentication
- Password Hashing

## Additional Tools
- Postman (API Testing)
- VS Code (Development)

---

# Project Modules

### Authentication Module
- User registration and login
- JWT-based session management
- Role-based access control

### Emotion Detection Module
- Text Emotion Detection (TextBlob)
- Face Emotion Detection (CNN Model)
- Speech Emotion Detection (MFCC + CNN)

### Emotion Fusion Engine
Combines results from all three modalities to determine the final emotion.

### Task Recommendation Module
Recommends appropriate tasks based on emotional state.

### Burnout Detection Module
Analyzes emotion history to detect stress patterns.

### HR Alert System
Automatically notifies HR when burnout risk is detected.

### HR Dashboard
Displays:
- Emotion distribution
- Stress trends
- KPI metrics
- Employee analytics

### Profile Management
Users can:
- Upload avatar
- Update profile
- Verify email
- Download emotion report

---

# Installation

## 1. Clone Repository

```bash
git clone https://github.com/MadeshRavichandran/AI-Powered-Task-Optimizer.git
cd AI-Powered-Task-Optimizer
```

---

## 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 3. Configure MongoDB

Update the MongoDB connection string in:

```
database/db.py
```

---

## 4. Start Backend

```bash
cd backend
python app.py
```

---

## 5. Start Frontend

```bash
cd frontend
streamlit run login.py
```

---

# Burnout Detection Logic

The system tracks emotional history.  
If multiple **stress detections occur within a time window**, the system flags burnout risk and triggers:

- HR dashboard alert
- Email notification

---

# Testing

Testing was performed using:

- Manual UI testing
- API testing with Postman
- MongoDB Atlas data verification

---

# Future Enhancements

- Train advanced emotion models using deep learning
- Deploy system on cloud (AWS / Azure)
- Mobile application integration
- Real-time notification system
- AI-based HR decision support

---

# Author

**Madesh R**  
M.Sc Artificial Intelligence & Machine Learning  
Coimbatore Institute of Technology
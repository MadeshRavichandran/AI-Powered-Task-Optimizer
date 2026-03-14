import cv2
import numpy as np
from tensorflow.keras.models import load_model

model = load_model("models/FER_model.h5",compile=False)

emotion_map = {
    0: "Stressed",   # angry
    1: "Stressed",   # disgust
    2: "Stressed",   # fear
    3: "Happy",      # happy
    4: "Neutral",    # neutral
    5: "Stressed",   # sad
    6: "Neutral"     # surprise
}

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

def detect_face_emotion(frame):
    if frame is None:
        return "Neutral", 0.5

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    if len(faces) == 0:
        return "Neutral", 0.5

    x, y, w, h = faces[0]
    roi = gray[y:y+h, x:x+w]
    roi = cv2.resize(roi, (48, 48))
    roi = roi / 255.0
    roi = roi.reshape(1, 48, 48, 1)

    pred = model.predict(roi)
    emotion_index = pred.argmax()
    confidence = float(pred[0][emotion_index])

    return emotion_map[emotion_index], confidence

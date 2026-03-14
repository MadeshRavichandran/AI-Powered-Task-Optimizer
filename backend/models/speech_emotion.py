import librosa
import numpy as np

emotion_map = {
    "low_energy": "Neutral",
    "medium_energy": "Happy",
    "high_energy": "Stressed"
}

def detect_speech_emotion(audio_path):
    try:
        y, sr = librosa.load(audio_path, duration=3)

        # Root Mean Square Energy
        rms = np.mean(librosa.feature.rms(y=y))

        # Pitch estimation
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        pitch = np.mean(pitches[magnitudes > np.median(magnitudes)])

        # Basic energy-based classification
        if rms > 0.1:
            emotion = "Stressed"
            confidence = 0.7
        elif rms > 0.05:
            emotion = "Happy"
            confidence = 0.6
        else:
            emotion = "Neutral"
            confidence = 0.5

        return emotion, float(confidence)

    except Exception:
        return "Neutral", 0.5
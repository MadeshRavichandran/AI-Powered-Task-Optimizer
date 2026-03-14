def recommend_task(emotion):
    return {
        "Happy": "Creative / High-focus tasks",
        "Neutral": "Routine / Documentation tasks",
        "Stressed": "Low-pressure / Support tasks"
    }.get(emotion, "General tasks")

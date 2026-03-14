from textblob import TextBlob

def detect_text_emotion(text):
    polarity = TextBlob(text).sentiment.polarity

    if polarity > 0.3:
        return "Happy", abs(polarity)
    elif polarity < -0.3:
        return "Stressed", abs(polarity)
    return "Neutral", 1 - abs(polarity)

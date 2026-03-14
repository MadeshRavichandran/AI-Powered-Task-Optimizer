def fuse_emotions(results):
    text_e, text_c = results[0]
    face_e, face_c = results[1]
    speech_e, speech_c = results[2]

    text_c = float(text_c)
    face_c = float(face_c)
    speech_c = float(speech_c)

    # Strong text override
    if text_c >= 0.6:
        return text_e

    votes = {}

    # Add text vote
    votes[text_e] = votes.get(text_e, 0) + text_c * 3

    # Add face vote
    votes[face_e] = votes.get(face_e, 0) + face_c * 1.5

    # Add speech vote
    votes[speech_e] = votes.get(speech_e, 0) + speech_c * 1.0

    return max(votes, key=votes.get)
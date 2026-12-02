from faster_whisper import WhisperModel

def transcribe(path, minutes=25):
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(path, vad_filter=True)    # language is auto-detected
    rows = []
    for s in segments:
        if s.start > minutes * 60:                            # stop early to save time
            break
        rows.append((s.start, s.end, "Speaker", s.text.strip()))
    return rows
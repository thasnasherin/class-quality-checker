import os, tempfile
import streamlit as st
from dotenv import load_dotenv
from features import load, features
from ai import ask
from video import look
from judge import judge
from speech import transcribe

load_dotenv()
st.set_page_config(page_title="Class Quality Checker")
st.title("Class Quality Checker")
st.caption("Upload a class recording to get a quality rating with reasons. Files are deleted after processing.")

# password = os.getenv("APP_PASSWORD")                  # optional (so recordings stay private)
# if password and st.text_input("Password", type="password") != password:
#     st.stop()

video = st.file_uploader("Class recording", type=["mp4", "mkv", "mov", "webm"])
vtt = st.file_uploader("Transcript (.vtt, optional - skips speech-to-text)", type=["vtt"])
minutes = st.slider("If there is no transcript: minutes of speech to transcribe", 5, 60, 25)

def save(upload, suffix):
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as f:
        f.write(upload.getbuffer())
    return f.name

def assess(video, vtt, minutes):
    paths = []
    try:
        mp4 = save(video, ".mp4"); paths.append(mp4)
        if vtt:
            vp = save(vtt, ".vtt"); paths.append(vp); rows = load(vp)
        else:
            rows = transcribe(mp4, minutes)
        if not rows:
            raise ValueError("No speech was found in the recording.")
        ai, teacher = ask(rows)
        f = features(rows, teacher)
        unknown = len({r[2] for r in rows}) == 1           # Whisper gives no speaker names
        if unknown:
            f["kid_turns"] = ai.get("child_replies", 0)
            f["kid_per_min"] = round(f["kid_turns"] / max(f["mins"], 1), 1)
            f["kids"] = ai.get("kids_named", 0)
        v = look(mp4)
        grade, pts, notes = judge(f, ai, v)
        if unknown:
            notes.append("No speaker labels were available, so child participation is an estimate.")
        if not vtt:
            notes.append(f"Speech-to-text covered the first {minutes} minutes only.")
        return grade, pts, notes, f, v
    finally:
        for p in paths:                                    # never keep the recording
            os.remove(p)

if video and st.button("Assess class"):
    try:
        with st.spinner("Analysing... this can take a few minutes for a long class"):
            grade, pts, notes, f, v = assess(video, vtt, minutes)
        st.header(f"Rating: {grade}")
        st.caption(f"Score {pts} / 9 · teacher: {f['teacher']} · {f['mins']} min analysed")
        for n in notes:
            st.write("• " + n)
        with st.expander("Numbers behind the rating"):
            st.json({"transcript": f, "video": v})
    except Exception as e:
        st.error(f"Could not assess this recording: {e}")
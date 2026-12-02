---
title: Class Quality Checker
sdk: streamlit
app_file: app.py
---

# Class Quality Checker

Rates an online class recording as Poor / Average / Good / Excellent and explains why.

## How it works
1. Transcript: the uploaded .vtt, or local speech-to-text (faster-whisper) if none.
2. Transcript numbers: how often children speak, gaps, teacher talk share.
3. Gemini reads an anonymised transcript (names replaced) and scores rapport and homework with evidence.
4. OpenCV samples 40 frames: detects the 8x8 backdrop logo and whether a face is visible.
5. Plain rules in judge.py turn these into a grade. Rules were checked against 10 labelled sample classes.

## Run locally
    pip install -r requirements.txt
    copy .env.example .env     (add your GEMINI_API_KEY)
    streamlit run app.py

## Data handling
Uploads are saved to a temp file and deleted after processing. Video and audio never leave the
machine. Only anonymised transcript text is sent to Gemini (free tier: Google may use it to
improve its products). No recordings or keys are in this repo.
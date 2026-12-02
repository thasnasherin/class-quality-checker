def judge(f, ai, v):
    # f = transcript numbers, ai = Gemini checklist, v = video numbers
    pts, notes = 0, []
    if v["best"] >= 0.8:
        pts += 3
        notes.append("The standard 8x8 backdrop was detected on screen.")
    else:
        notes.append("The 8x8 backdrop was not clearly detected in any sampled frame, "
                     "so the background may be missing or non-standard.")
    for key, label in (("rapport", "Rapport building"), ("homework", "Homework")):
        a = ai.get(key, {})
        pts += a.get("score", 0)
        notes.append(f"{label}: {a.get('score', 0)}/2. {a.get('evidence', 'No evidence found.')}")
    k = f["kid_per_min"]
    if k is None:
        notes.append("Child participation could not be measured (no speaker labels in this recording).")
    else:
        pts += 2 if k >= 8 else 1 if k >= 4 else 0
        notes.append(f"Children spoke {k} times per minute ({f['kid_turns']} turns by {f['kids']} children).")
    if v["face_pct"] < 10:
        pts -= 1
        notes.append("A face was visible in very few sampled frames. Was the camera off or the face hidden?")
    grade = "Excellent" if pts >= 7 else "Good" if pts >= 5 else "Average" if pts >= 3 else "Poor"
    return grade, pts, notes
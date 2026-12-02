import os, re, json, time, difflib
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"
CHECKS = ["rapport", "individual", "new_joiners", "homework", "conclusion", "energy"]

PROMPT = """You review the transcript of an online class for children. Speaker names are
anonymised (S1, S2...) and [name] marks a person's name. The text is auto-generated, noisy,
and may mix Malayalam and English.
First find the teacher (the speaker who leads and explains). Then score each check 0, 1 or 2:
0 = absent or not evident, 1 = present but brief or only for one or two children,
2 = clear and consistent through the class. Be strict: a typical class scores 2 on only
two or three checks. Give ONE short evidence line in English with a timestamp for each.
Never write any person's name in the evidence: say "a child" or "the teacher" instead.
- rapport: friendly greeting or small talk with the children before the lesson starts
- individual: teacher asks individual children by name and waits for their answer
- new_joiners: new children are given time to introduce themselves
- homework: homework or a practice task is given
- conclusion: the lesson is summarised and closed properly
- energy: teacher sounds energetic, warm and encouraging (not flat or scolding)
Also count "kids_named": how many different children the teacher gave a turn to by name.
If every line has the same speaker label, speakers are unknown: work out who is who from
the content, and estimate "child_replies": how many separate times a child spoke.
Reply with JSON only: {"teacher": "S1", "kids_named": 4, "child_replies": 120, "rapport": {"score": 1, "evidence": "..."}, ...}
"""

def ask(rows):
    # swap real names for S1, S2... and [name] so no child's name leaves this laptop
    names = {w.lower() for _, _, who, _ in rows for w in re.findall(r"\w+", who) if len(w) > 2}

    def hide(text):   # also catches mis-spelled names ("Gautam" vs "Gautham")
        return " ".join("[name]" if difflib.get_close_matches(re.sub(r"\W", "", w).lower(), names, 1, 0.8)
                        else w for w in text.split())

    ids, lines = {}, []
    for start, _, who, text in rows:
        sid = ids.setdefault(who, f"S{len(ids) + 1}")
        lines.append(f"[{int(start // 60)}:{int(start % 60):02d}] {sid}: {hide(text)}")
    for tries in range(5):                         
        try:
            reply = client.models.generate_content(
                model=MODEL,
                contents=PROMPT + "\n" + "\n".join(lines),
                config=types.GenerateContentConfig(response_mime_type="application/json"),
            )
            break
        except Exception:
            if tries == 4:
                raise
            time.sleep(20)
    result = json.loads(reply.text)
    real = {v: k for k, v in ids.items()}          # S1 -> real name, kept on our side only
    return result, real.get(result.get("teacher"))

if __name__ == "__main__":                          # quick test on all sample classes
    import glob, sys
    from features import load
    for path in sorted(glob.glob(os.path.join(sys.argv[1], "*", "*.vtt"))):
        result, teacher = ask(load(path))
        scores = " ".join(f"{k[:4]}={result.get(k, {}).get('score', 0)}" for k in CHECKS)
        print(path.split(os.sep)[-2], os.path.basename(path)[:12], teacher,
              f"named={result.get('kids_named')}", scores, flush=True)
        time.sleep(15)                              # stay under the free rate limit
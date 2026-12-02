import glob, os, sys, time
from features import load, features
from ai import ask
from video import look
from judge import judge

for folder in sorted(glob.glob(os.path.join(sys.argv[1], "*"))):
    if os.path.basename(folder) == "demo":
        continue
    for vtt in sorted(glob.glob(os.path.join(folder, "*.vtt"))):
        code = os.path.basename(vtt)[:4].lower()
        mp4 = next(p for p in glob.glob(os.path.join(folder, "*.mp4"))
                   if os.path.basename(p)[:4].lower() == code)
        rows = load(vtt)
        ai, teacher = ask(rows)
        grade, pts, _ = judge(features(rows, teacher), ai, look(mp4))
        print(os.path.basename(folder), code, pts, grade, flush=True)
        time.sleep(15)
import glob, os, sys
from collections import Counter

def load(path):
    rows = []
    for block in open(path, encoding="utf-8").read().split("\n\n"):
        lines = block.strip().splitlines()
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        start, end = [sum(float(p) * 60**i for i, p in enumerate(reversed(t.split(":"))))
                      for t in lines[1].split(" --> ")]
        who, _, text = " ".join(lines[2:]).partition(": ")
        rows.append((start, end, who, text))
    return rows

def features(rows, teacher=None):
    words = Counter()
    for _, _, who, text in rows:
        words[who] += len(text.split())
    teacher = teacher or rows[0][2]  # the first person to speak
    mine = [r for r in rows if r[2] == teacher]
    end = rows[-1][1]
    gaps = [b[0] - a[1] for a, b in zip(rows, rows[1:])]
    first = " ".join(r[3] for r in rows if r[0] < rows[0][0] + 240).lower()
    last = " ".join(r[3] for r in rows if r[0] > end - 180).lower()
    said = " ".join(r[3] for r in mine).lower()
    return {
        "teacher": teacher,
        "mins": round(end / 60),
        "teacher_share": round(words[teacher] / sum(words.values()), 2),
        "questions": sum(r[3].strip().endswith("?") for r in mine),
        "kids": len(words) - 1,
        "kid_turns": len(rows) - len(mine),
        "kid_per_min": round((len(rows) - len(mine)) / (end / 60), 1),
        "longest_gap_s": round(max(gaps)),
        "greets_early": any(w in first for w in ("hello", "hi ", "how are you", "welcome")),
        "homework": "homework" in said or "home work" in said,
        "closing": any(w in last for w in ("bye", "see you", "thank you")),
    }

if __name__ == "__main__":
    for path in sorted(glob.glob(os.path.join(sys.argv[1], "*", "*.vtt"))):
        print(path.split(os.sep)[-2], os.path.basename(path)[:12], features(load(path)))
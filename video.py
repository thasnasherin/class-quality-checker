import cv2, numpy as np

BG = cv2.imread("bg.png", 0)                       # the "88" logo crop
FACE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
SIZES = [cv2.resize(BG, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) for s in np.arange(0.2, 1.3, 0.1)]

def look(path, n=40):
    cap = cv2.VideoCapture(path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    seen = bg = face = 0
    best = 0.0
    for i in np.linspace(total * 0.03, total * 0.97, n):      # n frames spread over the class
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, frame = cap.read()
        if not ok:
            continue
        g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        g = cv2.resize(g, (960, int(960 * g.shape[0] / g.shape[1])))   # same width for every video
        seen += 1
        face += len(FACE.detectMultiScale(g, 1.1, 5, minSize=(40, 40))) > 0
        # shrink or grow the logo (not the frame) and keep the best match
        score = max(cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED).max()
                    for t in SIZES if t.shape[0] <= g.shape[0] and t.shape[1] <= g.shape[1])
        best = max(best, float(score))
        bg += score > 0.5
    cap.release()                                   # close the video so the temp file can be deleted
    return {"frames": seen, "face_pct": round(100 * face / seen),
            "backdrop_pct": round(100 * bg / seen), "best": round(best, 2)}

if __name__ == "__main__":
    import glob, os, sys
    for p in sorted(glob.glob(os.path.join(sys.argv[1], "*", "*.mp4"))):
        print(p.split(os.sep)[-2], os.path.basename(p)[:12], look(p), flush=True)
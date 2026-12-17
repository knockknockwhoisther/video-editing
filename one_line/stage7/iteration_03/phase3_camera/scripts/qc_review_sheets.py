"""QC review sheets: all 181 re-rendered frames 480-660 of the final film, 16 per sheet, labelled with
frame / reel time / what the hero read is (O = an original 24 fps frame, I = interpolated, - = no smooth read) /
on-screen difference from the stepped render (max levels)."""
import csv, json, collections, cv2, numpy as np
rows = list(csv.DictReader(open("qc/interp_audit.csv")))
k = collections.defaultdict(set)
for r in rows: k[int(r["f"])].add("O" if r["kind"] == "original" else "I")
vis = json.load(open("qc/film_vs_stepped_diff.json"))
fr = list(range(480, 661)); w, h = 240, 427; n = 16
for s in range(0, len(fr), n):
    S = np.full((2 * h + 30, 8 * w, 3), 235, np.uint8)
    for q, f in enumerate(fr[s:s + n]):
        im = cv2.resize(cv2.imread(f"frames/film_p3/{f:05d}.png"), (w, h), interpolation=cv2.INTER_AREA)
        lab = f"{f} {f/30:.2f}s {''.join(sorted(k[f])) or '-'} d{vis[str(f)][0]}"
        cv2.rectangle(im, (0, 0), (w, 18), (238, 236, 230), -1); cv2.putText(im, lab, (3, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (60, 6, 225), 1)
        S[(q // 8) * (h + 30):(q // 8) * (h + 30) + h, (q % 8) * w:(q % 8 + 1) * w] = im
    cv2.imwrite(f"qc/review_{fr[s]:03d}-{fr[min(s + n, len(fr)) - 1]:03d}.jpg", S, [cv2.IMWRITE_JPEG_QUALITY, 90])

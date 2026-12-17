"""stage4/ONE_LINE_stage4_contact_sheet.jpg: frames grabbed from the RENDERED Stage 4 previews (reel time labels)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "_lib")); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
import contact_sheet as cs
from contact_sheet import grab, font, TW, TH, GAP, LEFT, ROW_H, PAPER, INK, RED
import tl

ROWS = {
    "S1": ("page · tracked line from the tyre · ticks on beats · 90° · the tilt", [0.3, 1.0, 1.8, 2.6, 3.4, 4.1, 4.75]),
    "S2": ("drop: LINE falls · page becomes floor · figures stand · low chase", [4.95, 5.15, 5.5, 5.9, 6.3, 6.8, 7.25]),
    "S3": ("FIG. 10 decelerates to 15% · visor tracked · the hole opens", [7.4, 7.9, 8.4, 8.9, 9.3, 9.55, 9.72]),
    "S4": ("through the visor · footage corridor · S-bend · climb · split", [9.82, 10.2, 10.7, 11.2, 11.8, 12.4, 12.75]),
    "S5": ("crest the window · underline THROTTLE · letters stand · swoop", [12.85, 13.0, 13.5, 14.3, 14.9, 15.5, 16.4]),
    "S6": ("bank · through the counter of the O · the next shot fills frame", [17.15, 17.35, 17.5, 17.75, 18.1, 18.5, 18.85]),
    "S7": ("matched frame · pivot to 62.2° · sweep · orbit · fill · converge", [18.95, 19.15, 19.45, 19.9, 20.6, 21.3, 21.85]),
    "S8": ("music cut · wordmark lifts · hairline · ONE LINE. · hold", [22.0, 22.15, 22.4, 22.8, 23.3, 24.0, 24.9]),
}


def main():
    n = 7
    W = LEFT + n * TW + (n - 1) * GAP + 40
    H = 150 + len(ROWS) * ROW_H + 40
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    big = font("Archivo-VF.ttf", 60, 900, 62)
    mono = font("IBMPlexMono-Regular.ttf", 17)
    mono_b = font("IBMPlexMono-Medium.ttf", 20)
    d.text((40, 36), "ONE LINE", fill=INK, font=big)
    d.text((40, 108), "STAGE 4 · EIGHT SEQUENCES, ONE 25 s TIMELINE · FRAMES FROM THE RENDERED PREVIEWS (REEL TIME, s)",
           fill=INK, font=mono)
    d.line([(40, 136), (W - 40, 136)], fill=RED, width=4)
    for r, (sid, name, t0, t1) in enumerate(tl.SEQS):
        sub, ts = ROWS[sid]
        y = 160 + r * ROW_H
        mp4 = os.path.join(ROOT, "stage4", "previews", f"{sid}_{name.lower().replace(' ', '_')}.mp4")
        d.text((40, y + 4), f"{sid}  {name}", fill=INK, font=mono_b)
        d.text((40, y + 32), f"{t0:.3f} – {t1:.3f}  ({t1 - t0:.3f} s)", fill=RED, font=mono)
        yy = y + 64
        for wd in sub.split(" · "):
            d.text((40, yy), wd, fill=(90, 88, 84), font=mono)
            yy += 24
        for i, t in enumerate(ts):
            x = LEFT + i * (TW + GAP)
            try:
                fr = grab(mp4, t - t0)
            except ValueError:
                fr = grab(mp4, t - t0 - 0.04); print("nudged", sid, t)
            im.paste(fr, (x, y))
            d.text((x, y + TH + 6), f"{t:.2f}", fill=INK, font=mono)
    out = os.path.join(ROOT, "stage4", "ONE_LINE_stage4_contact_sheet.jpg")
    im.save(out, quality=90)
    print(out)


if __name__ == "__main__":
    main()

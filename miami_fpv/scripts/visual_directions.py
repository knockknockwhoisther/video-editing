"""Render one style board per creative direction (stills only, from real source frames).
Input: visual_directions/frames/f_XXX.X.png (1920x1080, extracted from the 2160p source).
Output: visual_directions/D1..D5_*.jpg + overview.jpg. Run from miami_fpv/."""
import json, numpy as np, librosa
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops

FR = "visual_directions/frames/f_{:05.1f}.png"
OUT = "visual_directions/"
FONTS = "../graphics/fonts/"
W, H = 1920, 1080
BG, INK, DIM, ACC = (14, 14, 16), (240, 238, 232), (140, 140, 146), (255, 196, 0)

def font(name, size): return ImageFont.truetype(FONTS + name, size)
def fr(t): return Image.open(FR.format(t)).convert("RGB")
def fit(im, w, h):
    return ImageOps.fit(im, (w, h), Image.LANCZOS)

# ---------- song strip (real RMS from the MP3) ----------
Y, SR = librosa.load("source/audio/zindagi_meri_dance_dance.mp3", sr=22050)
BEATS = np.array(json.load(open("analysis/song_analysis.json"))["beats"])
def song_strip(w, h, t0, t1, marks):
    im = Image.new("RGB", (w, h), (24, 24, 28)); d = ImageDraw.Draw(im)
    seg = Y[int(t0 * SR):int(t1 * SR)]
    n = w // 3; chunks = np.array_split(np.abs(seg), n)
    env = np.array([c.max() if len(c) else 0 for c in chunks]); env = env / (env.max() + 1e-9)
    for i, v in enumerate(env):
        x = i * 3; bh = v * (h - 30) / 2; cy = (h - 18) / 2
        d.rectangle([x, cy - bh, x + 1, cy + bh], fill=(110, 110, 120))
    for b in BEATS[(BEATS >= t0) & (BEATS < t1)]:
        x = (b - t0) / (t1 - t0) * w; d.line([x, h - 16, x, h - 10], fill=(90, 90, 96))
    f = font("IBMPlexMono-Medium.ttf", 15)
    for t, lab, col in marks:
        x = (t - t0) / (t1 - t0) * w
        d.line([x, 0, x, h - 18], fill=col, width=3)
        d.text((min(x + 6, w - 230), 4), lab, font=f, fill=col)
    mm = lambda s: f"{int(s)//60}:{s%60:04.1f}"
    d.text((4, h - 17), mm(t0), font=f, fill=DIM); d.text((w - 70, h - 17), mm(t1), font=f, fill=DIM)
    return im

def board(title, sub, tag):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.text((40, 26), tag, font=font("IBMPlexMono-Medium.ttf", 20), fill=ACC)
    d.text((40, 52), title, font=font("Anton-Regular.ttf", 58), fill=INK)
    d.text((40, 128), sub, font=font("IBMPlexMono-Regular.ttf", 19), fill=DIM)
    return im, d

def label(d, xy, txt, size=16, col=INK):
    f = font("IBMPlexMono-Medium.ttf", size); x, y = xy
    bb = d.textbbox((x, y), txt, font=f); d.rectangle([bb[0]-5, bb[1]-3, bb[2]+5, bb[3]+3], fill=(0, 0, 0))
    d.text((x, y), txt, font=f, fill=col)

def grain(im, amt=10, seed=0):
    rng = np.random.default_rng(seed); a = np.asarray(im).astype(np.int16)
    n = rng.normal(0, amt, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))

def flash(im, k=0.55):  # beat flash: lifted whites, slight overexposure
    return Image.blend(im, Image.new("RGB", im.size, (255, 250, 240)), k)

def punch(im, z):
    w, h = im.size; cw, ch = int(w / z), int(h / z)
    return im.crop(((w - cw)//2, (h - ch)//2, (w + cw)//2, (h + ch)//2)).resize((w, h), Image.LANCZOS)

def rgb_split(im, px=8):
    r, g, b = im.split()
    return Image.merge("RGB", (ImageChops.offset(r, px, 0), g, ImageChops.offset(b, -px, 0)))

def zoom_blur(im, steps=8, z=1.06):
    acc = np.asarray(im).astype(np.float32)
    for i in range(1, steps):
        acc += np.asarray(punch(im, 1 + (z - 1) * i / steps)).astype(np.float32)
    return Image.fromarray((acc / steps).astype(np.uint8))

# =============== D1 DANCE DANCE ===============
def d1():
    im, d = board("1 · DANCE DANCE", "54 s · 16:9 4K · music 4:48.0 → 5:42.2 · build under first 23 s, groove drops on the water-skier",
                  "DIRECTION 1 — FULL-LENGTH BEAT-SYNCED MUSIC VIDEO")
    hero = rgb_split(punch(fr(26.0), 1.12), 6)
    im.paste(fit(hero, 1160, 652), (40, 170))
    label(d, (56, 186), "DROP · song 5:11.36 → edit 0:23.4 · water-skier reveal, 112% punch-in + RGB split for 2 frames", 17, ACC)
    xs, y = 1220, 170
    cells = [(fit(zoom_blur(fr(1.0), 10, 1.08), 640, 360), "whip transitions on beat (zoom-blur)"),
             (fit(flash(fr(8.0), .45), 640, 360), "2-frame flash on each bar of the drop")]
    for i, (c, t) in enumerate(cells):
        im.paste(c.resize((660, 315)), (xs, y + i * 337)); label(d, (xs + 12, y + i * 337 + 10), t, 15)
    # sequence of retimed shots
    seq = [(0.5, "0:00 causeway"), (7.0, "0:05 donut freeze"), (13.0, "0:09 spiral"), (20.0, "0:15 glades"),
           (26.0, "0:23 DROP"), (36.0, "0:31 stadium"), (46.0, "0:41 drift"), (49.0, "0:47 skyline")]
    for i, (t, lab) in enumerate(seq):
        x = 40 + i * 232; th = fit(fr(t), 222, 125)
        if t == 26.0: th = ImageOps.expand(th.resize((214, 117)), 4, fill=ACC)
        im.paste(th, (x, 838)); label(d, (x + 6, 842), lab, 13, ACC if t == 26.0 else INK)
    im.paste(song_strip(1840, 96, 288.0, 342.2, [(293.85, "build (half-time kick)", (120, 180, 255)),
                                                  (311.36, "DROP 5:11.36", ACC)]), (40, 975))
    im.save(OUT + "D1_dance_dance.jpg", quality=90)

# =============== D2 THE BREAK ===============
def d2():
    im, d = board("2 · THE BREAK", "~45 s · 16:9 4K · music 2:52.0 → ~3:37 · song cuts out for 8.5 s over the spiral, kick returns on the breakout",
                  "DIRECTION 2 — SILENCE, THEN DROP")
    # left: silence — desaturated, cool, ghosted 13/14
    a = Image.blend(fr(13.0), fr(14.0), .45)
    a = ImageEnhance.Color(a).enhance(.25); a = ImageEnhance.Brightness(a).enhance(.82)
    a = Image.blend(a, Image.new("RGB", a.size, (40, 60, 80)), .18)
    b = ImageEnhance.Contrast(ImageEnhance.Color(fr(17.0)).enhance(1.25)).enhance(1.1)
    im.paste(fit(a, 900, 560), (40, 175)); im.paste(fit(b, 900, 560), (980, 175))
    f = font("Anton-Regular.ttf", 64)
    d.text((70, 640), "— silence —", font=f, fill=(220, 225, 230))
    label(d, (56, 190), "6.3 s–14.8 s · spiral car park at 50%, desaturated, original audio low-passed", 16)
    d.text((1010, 640), "KICK 3:06.83", font=f, fill=ACC)
    label(d, (996, 190), "14.8 s · breakout onto paddock straight, full colour, hard on the kick", 16, ACC)
    seq = [(0.5, "0:00"), (7.0, "0:03"), (13.0, "0:06 music off"), (14.0, "0:10"), (17.0, "0:14.8 KICK"),
           (27.0, "0:19"), (34.0, "0:25"), (37.5, "0:31"), (46.0, "0:38 → black")]
    for i, (t, lab) in enumerate(seq):
        x = 40 + i * 206; th = fit(fr(t), 196, 110)
        if t in (13.0, 14.0): th = ImageEnhance.Color(th).enhance(.25)
        im.paste(th, (x, 760)); label(d, (x + 5, 764), lab, 13, ACC if "KICK" in lab else INK)
    im.paste(song_strip(1840, 150, 172.0, 217.0, [(178.33, "music out 2:58.3", (120, 180, 255)),
                                                   (186.83, "KICK IN 3:06.83", ACC)]), (40, 900))
    im.save(OUT + "D2_the_break.jpg", quality=90)

# =============== D3 RETRO POSTER ===============
def poster(src, title, credit, seed):
    p = ImageEnhance.Color(src).enhance(1.5)
    p = ImageOps.posterize(ImageEnhance.Contrast(p).enhance(1.25), 4)
    a = np.asarray(p).astype(np.float32)
    warm = np.array([1.10, 0.97, 0.78]); a = np.clip(a * warm + np.array([18, 8, -6]), 0, 255)
    # halftone-ish dot screen on luminance
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    dots = (np.sin(xx * 0.55) * np.sin(yy * 0.55) > 0.55).astype(np.float32)[..., None]
    a = a * (1 - 0.10 * dots)
    p = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.SMOOTH)
    p = grain(p, 9, seed)
    paper = Image.new("RGB", p.size, (236, 214, 170))
    p = Image.blend(p, paper, .14)
    d = ImageDraw.Draw(p); W2, H2 = p.size
    # frame border like a printed one-sheet
    d.rectangle([10, 10, W2 - 11, H2 - 11], outline=(236, 214, 170), width=14)
    ft = font("RubikMonoOne-Regular.ttf", int(H2 * .095))
    lines = title.split("\n"); y = int(H2 * .60)
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=ft); x = (W2 - (bb[2] - bb[0])) // 2
        for k in range(12, 0, -1):  # extruded 3D shadow
            d.text((x + k, y + k), ln, font=ft, fill=(150, 20, 30))
        d.text((x - 3, y - 3), ln, font=ft, fill=(40, 10, 10))
        d.text((x, y), ln, font=ft, fill=(255, 205, 40))
        y += int((bb[3] - bb[1]) * 1.25)
    fc = font("Oswald.ttf", int(H2 * .045))
    bb = d.textbbox((0, 0), credit, font=fc)
    d.text(((W2 - (bb[2] - bb[0])) // 2, H2 - int(H2 * .11)), credit, font=fc, fill=(255, 240, 210),
           stroke_width=3, stroke_fill=(60, 10, 10))
    return p

def d3():
    im, d = board("3 · RETRO POSTER", "~35 s · 16:9 4K · music ~2:05 → 2:40 · 1989 Bollywood one-sheet bookends, poster 'comes alive' on the downbeat",
                  "DIRECTION 3 — PAINTED-POSTER BOOKENDS")
    open_p = poster(fr(8.0), "ZINDAGI MERI\nDANCE DANCE", "STARRING  #33   ·   MIAMI   ·   IN COLOUR", 1)
    im.paste(fit(open_p, 1180, 664), (40, 170)); label(d, (56, 184), "OPEN · poster still (donut 8.0 s) — unfreezes into footage on beat 1", 16, ACC)
    end_p = poster(fr(49.0), "THE END", "A JOHNNY FPV FLIGHT  ·  RE-CUT 2026", 2)
    im.paste(fit(end_p, 640, 360), (1240, 170)); label(d, (1252, 182), "CLOSE · skyline freezes back to poster", 15, ACC)
    mid = fit(fr(26.0), 640, 290); im.paste(mid, (1240, 544)); label(d, (1252, 556), "MIDDLE · footage untreated, beat-cut best-of", 15)
    seq = [(8.0, "poster"), (7.0, "0:02"), (14.0, "0:06"), (26.0, "0:11"), (34.0, "0:16"), (36.0, "0:21"), (46.0, "0:27"), (49.0, "THE END")]
    for i, (t, lab) in enumerate(seq):
        x = 40 + i * 232; th = fit(fr(t), 222, 112)
        if lab in ("poster", "THE END"): th = fit(open_p if lab == "poster" else end_p, 222, 112)
        im.paste(th, (x, 850)); label(d, (x + 6, 854), lab, 13)
    im.paste(song_strip(1840, 96, 125.0, 160.0, [(143.82, "fill 2:23.8", (120, 180, 255)), (146.08, "back in 2:26.1", ACC)]), (40, 975))
    im.save(OUT + "D3_retro_poster.jpg", quality=90)

# =============== D4 REEL ===============
def vcrop(t, cx):
    im = fr(t); cw = 608; x0 = int(np.clip(cx - cw / 2, 0, 1920 - cw))
    return im.crop((x0, 0, x0 + cw, 1080))

def d4():
    im, d = board("4 · REEL", "30 s · 9:16 1080×1920 (crop 1215×2160 from 4K) · music 3:06.83 → ~3:37 · kick on frame 1 · loops",
                  "DIRECTION 4 — VERTICAL FOR INSTAGRAM / SHORTS")
    shots = [(7.0, 1380, "0:00 HOOK · #33 smoke"), (14.0, 960, "0:02 spiral"), (26.0, 1120, "0:06 skier"),
             (34.0, 1500, "0:11 dust plume"), (37.5, 815, "0:16 stadium"), (46.0, 1005, "0:21 drift"), (49.0, 940, "0:27 skyline → loop")]
    pw, ph = 250, 444
    for i, (t, cx, lab) in enumerate(shots):
        x = 40 + i * 264; v = vcrop(t, cx).resize((pw, ph), Image.LANCZOS)
        if i == 0:
            v = v.copy(); dv = ImageDraw.Draw(v)
            ft = font("Anton-Regular.ttf", 46)
            dv.text((18, 300), "MIAMI", font=ft, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
            dv.text((18, 350), "DANCE DANCE", font=font("Anton-Regular.ttf", 30), fill=ACC, stroke_width=2, stroke_fill=(0, 0, 0))
        im.paste(ImageOps.expand(v, 3, fill=ACC if i == 0 else (60, 60, 66)), (x, 185))
        label(d, (x + 4, 645), lab, 13, ACC if i == 0 else INK)
    # crop guide on a full frame
    g = fr(7.0).copy(); dg = ImageDraw.Draw(g)
    dg.rectangle([1380 - 304, 0, 1380 + 304, 1079], outline=ACC, width=8)
    g = fit(g, 480, 270); im.paste(g, (40, 690)); label(d, (50, 698), "tracking crop follows the car", 13, ACC)
    d.text((540, 700), "Left out (car too small for vertical):\n 9 s · 16–17 s · 43–45 s\nLast frame matched to first so the Reel loops.",
           font=font("IBMPlexMono-Regular.ttf", 18), fill=DIM)
    im.paste(song_strip(1840, 96, 186.83, 216.83, [(186.83, "KICK frame 1", ACC)]), (40, 975))
    im.save(OUT + "D4_reel.jpg", quality=90)

# =============== D5 POSTCARD ===============
def postcard(t, cap, coord, seed):
    p = fr(t); p = ImageEnhance.Color(p).enhance(1.1); p = ImageEnhance.Contrast(p).enhance(1.06)
    a = np.asarray(p).astype(np.float32); a = a * np.array([1.03, 1.0, 0.96]); p = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    p = grain(p, 6, seed); bar = int((1080 - 1920 / 2.39) / 2)
    d = ImageDraw.Draw(p); d.rectangle([0, 0, 1920, bar], fill=(0, 0, 0)); d.rectangle([0, 1080 - bar, 1920, 1080], fill=(0, 0, 0))
    d.text((96, 1080 - bar - 150), cap, font=font("InstrumentSerif-Italic.ttf", 104), fill=(250, 246, 236))
    d.text((100, 1080 - bar - 42), coord, font=font("IBMPlexMono-Regular.ttf", 24), fill=(230, 226, 216))
    return p

def d5():
    im, d = board("5 · POSTCARD FROM MIAMI", "25 s · 2.39:1 letterbox in 4K · music ~4:57 → 5:22 · five places, five held shots, cuts on bar lines",
                  "DIRECTION 5 — SHORT, CINEMATIC (ONE LINE spirit)")
    cards = [(0.5, "Causeway", "25.77° N  80.17° W  ·  01"), (11.0, "Garage", "LEVEL 3  ·  02"),
             (26.0, "Everglades", "25.76° N  80.48° W  ·  03"), (37.5, "Stadium", "DROP 5:11.36  ·  04"),
             (49.0, "Skyline", "MACARTHUR CAUSEWAY  ·  05")]
    hero = postcard(*cards[3], 3)
    im.paste(fit(hero, 1180, 664), (40, 170))
    for i, c in enumerate([cards[0], cards[2], cards[4]]):
        im.paste(postcard(*c, i).crop((0, 138, 1920, 942)).resize((640, 216), Image.LANCZOS), (1240, 170 + i * 224))
    for i, c in enumerate(cards):
        x = 40 + i * 370; th = postcard(*c, 10 + i).crop((0, 138, 1920, 942)).resize((286, 120), Image.LANCZOS)
        im.paste(th, (x, 850)); label(d, (x + 6, 854), f"{i*5}–{i*5+5} s  {c[1]}", 13, ACC if i == 3 else INK)
    im.paste(song_strip(1840, 96, 297.0, 322.0, [(297.0, "build", (120, 180, 255)), (311.36, "DROP 5:11.36 → stadium", ACC)]), (40, 975))
    im.save(OUT + "D5_postcard.jpg", quality=90)

if __name__ == "__main__":
    for f in (d1, d2, d3, d4, d5): f(); print("done", f.__name__)
    tiles = [Image.open(OUT + n).resize((960, 540), Image.LANCZOS) for n in
             ("D1_dance_dance.jpg", "D2_the_break.jpg", "D3_retro_poster.jpg", "D4_reel.jpg", "D5_postcard.jpg")]
    ov = Image.new("RGB", (1920, 1620), BG)
    for i, t in enumerate(tiles): ov.paste(t, ((i % 2) * 960, (i // 2) * 540))
    ImageDraw.Draw(ov).text((1000, 1300), "Miami FPV × Zindagi Meri Dance Dance\nvisual directions 1–5\nstills from source frames, not renders",
                            font=font("IBMPlexMono-Medium.ttf", 26), fill=DIM)
    ov.save(OUT + "overview.jpg", quality=88)

"""Build the source-footage manifest from the tagged visibility trace (logs/vis_*of4.jsonl).
Writes manifest.json (seed for the Phase 2 registry), manifest.csv and manifest_tables.md."""
import json, glob, os, collections, csv
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SEQ = [("S1", "THE PAGE", 0.0, 4.884), ("S2", "THE FLOOR", 4.884, 7.326), ("S3", "THE VISOR", 7.326, 9.768),
       ("S4", "THE CORRIDOR", 9.768, 12.821), ("S5", "THE WORD", 12.821, 17.094), ("S6", "THE COUNTER", 17.094, 18.926),
       ("S7", "THE MARK", 18.926, 21.978), ("S8", "THE LOCK", 21.978, 25.0)]
# what each draw site is, in the film (read from the code)
SITE = {
    "paper.py:272": "S1 page photograph FIG. 1 (flat image plane on the page; dive camera)",
    "paper.py:275": "S1 bike cut-out (matte vs clean plate) re-laid over the line",
    "page7.py:121": "S1 loupe: magnified crop following the tracked contact patch",
    "page7.py:201": "S1 frame-by-frame insets (cropped enlargements on elbow leaders)",
    "paper.py:248": "S1-S3 standing figure panels on the paper floor (perspective image planes)",
    "paper.py:307": "S2-S3 FIG. 10 panel -> visor portal (camera dives through it)",
    "corridor.py:137": "S4 corridor walls (perspective image planes, black world)",
    "corridor.py:117": "S4 exit window (portrait, left: one rider)",
    "corridor.py:121": "S4 exit window (split, right: second moment)",
    "crest7.py:157": "S4-S5 TIME RELIEF: exit window under the staircase (left half)",
    "crest7.py:160": "S4-S5 TIME RELIEF: exit window under the staircase (right half)",
    "corridor_frame.py:17": "S5 THROTTLE letters: footage faces on extruded type + glass-floor reflection",
    "corridor_frame.py:18": "S5 THROTTLE letters: footage faces on extruded type (main pass)",
    "typeworld.py:261": "S5-S6 the next racing shot seen through the counter, then full frame",
    "mark.py:144": "S6-S7 full-frame hero plate at the C->D seam",
    "cut7.py:252": "S7 CUT: full-frame hero plate, region being cut",
    "cut7.py:253": "S7 CUT: full-frame hero plate, remainder",
    "cut7.py:262": "S7 CUT: lifted / slipped cut regions",
    "cut7.py:277": "S7 CUT: release (falling off-cuts)",
    "cut7.py:283": "S7 CUT: falling pieces / separating prints",
    "cut7.py:297": "S7 CUT: separating prints (dimmed)",
    "cut7.py:304": "S7 the four logo pieces as footage prints (each its own clip)",
    "mark.py:263": "S7 pieces drawn as extruded prints (footage face)",
}
CODE = {  # code identifiers that point at each shot window
    (43.6, 48.4): "corridor.WALL_CLIPS[3]; exp_c.CLIPS[2] (typeworld); sky7.HT_CLIP (defined, not used by sky F)",
    (112.0, 116.8): "corridor.EXIT_L, corridor.EXIT_R (also via crest7); exp_c.CLIPS[7] (typeworld)",
    (127.6, 131.2): "paper.FIGS[6]; corridor.WALL_CLIPS[9]",
    (244.0, 248.6): "paper.FIGS[5]; corridor.WALL_CLIPS[2]; exp_c.CLIPS[0], CLIPS[1]",
    (279.2, 281.6): "paper.FIGS[0]",
    (449.4, 450.0): "paper.FIGS[7]; corridor.WALL_CLIPS[8]; exp_c.CLIPS[3]; exp_d.FOOT['C']",
    (488.0, 490.6): "mark.HERO (used by mark, forge7, cut7); typeworld.FINAL; corridor.WALL_CLIPS[0]",
    (617.6, 622.0): "paper.FIGS[1]; corridor.WALL_CLIPS[6]; exp_c.CLIPS[6]",
    (630.0, 636.0): "paper.FIGS[3]; corridor.WALL_CLIPS[1]; exp_c.CLIPS[4]; exp_d.FOOT['A']",
    (649.6, 650.6): "corridor.WALL_CLIPS[7]",
    (664.8, 672.0): "exp_a.SA, exp_a.SZ (page photo, loupe, insets, bike matte; tracking data trk666_*)",
    (666.0, 674.0): "paper.FIGS[2]; corridor.WALL_CLIPS[4]; exp_d.FOOT['D']",
    (719.0, 724.4): "exp_b.CLIP_P = portal.CLIP_P (FIG. 10 / visor portal)",
    (753.4, 754.6): "paper.FIGS[4]; corridor.WALL_CLIPS[5]; exp_c.CLIPS[5]; exp_d.FOOT['B']",
}


def segs(frames):
    fr = sorted(set(frames)); o = []
    for f in fr:
        if o and f == o[-1][1] + 1:
            o[-1][1] = f
        else:
            o.append([f, f])
    return [(a / 30, (b + 1) / 30) for a, b in o]


def seqs_of(frames):
    s = set()
    for f in frames:
        t = f / 30
        for sid, _, a, b in SEQ:
            if a <= t < b:
                s.add(sid)
    return sorted(s)


R = {}
for p in glob.glob(os.path.join(HERE, "logs", "vis_*of4.jsonl")):
    for ln in open(p):
        d = json.loads(ln); R[d["f"]] = d
assert len(R) == 750, len(R)
shots = collections.defaultdict(lambda: {"frames": [], "uses": collections.defaultdict(lambda: {"frames": [], "mag": [], "area": [], "st": []})})
for f in sorted(R):
    for shot, site, iw, ih, mag, area, al in R[f]["draws"]:
        k = (shot[0], shot[1]); s = ":".join(site.split(":")[:2])
        shots[k]["frames"].append(f)
        u = shots[k]["uses"][s]; u["frames"].append(f); u["st"].append(shot[2])
        if area >= 0.002 or area == -1:
            u["mag"].append(mag); u["area"].append(area)
MAG = collections.defaultdict(lambda: {"med": [], "max": []})
for p in glob.glob(os.path.join(HERE, "logs", "mag_*of4.jsonl")):
    for ln in open(p):
        d = json.loads(ln)
        for dr in d["draws"]:
            shot, site, iw, ih, mag, area, magx, n = dr[:8]
            if area == 0:
                continue
            kk = ((shot[0], shot[1]), ":".join(site.split(":")[:2]))
            MAG[kk]["med"].append(mag); MAG[kk]["max"].append(magx)
man = {"media": {"id": "MEDIA_SRC", "path": "source/footage/superbike_footage_640x268.mp4"}, "shots": []}
for k in sorted(shots):
    S = shots[k]
    uses = []
    for s, u in sorted(S["uses"].items(), key=lambda x: min(x[1]["frames"])):
        mm = MAG.get((k, s))
        m = np.array(mm["med"]) if mm and mm["med"] else np.array([0.0])
        mx = np.array(mm["max"]) if mm and mm["max"] else np.array([0.0])
        ar = np.array([a for a in u["area"] if a > 0] or [0.0])
        st = np.array(u["st"])
        # held frames: source time not advancing between consecutive visible reel frames
        fr = sorted(set(u["frames"])); stf = {}
        for f_, s_ in zip(u["frames"], u["st"]):
            stf.setdefault(f_, s_)
        held = sum(1 for i in range(1, len(fr)) if fr[i] == fr[i - 1] + 1 and abs(stf[fr[i]] - stf[fr[i - 1]]) < 1e-4)
        uses.append({"site": s, "what": SITE.get(s, s), "segments": [(round(a, 2), round(b, 2)) for a, b in segs(u["frames"])],
                     "sequences": seqs_of(u["frames"]), "src_t": (round(float(st.min()), 2), round(float(st.max()), 2)),
                     "mag640_med": round(float(np.median(m)), 2), "mag640_p90": round(float(np.percentile(m, 90)), 2),
                     "mag640_max": round(float(np.percentile(mx, 98)), 2),
                     "mag1920_med": round(float(np.median(m)) / 3, 2), "mag1920_p90": round(float(np.percentile(m, 90)) / 3, 2),
                     "mag1920_max": round(float(np.percentile(mx, 98)) / 3, 2),
                     "screen_max": round(float(ar.max()), 3), "frames": len(fr), "held_frames": held})
    man["shots"].append({"id": f"SHOT_{k[0]:05.1f}-{k[1]:05.1f}", "window": k, "code": CODE.get(k, ""),
                         "segments": [(round(a, 2), round(b, 2)) for a, b in segs(S["frames"])],
                         "sequences": seqs_of(S["frames"]), "frames_visible": len(set(S["frames"])), "uses": uses})
json.dump(man, open(os.path.join(HERE, "manifest.json"), "w"), indent=1)
with open(os.path.join(HERE, "manifest.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["asset_id", "src_window_s", "code_ids", "use_site", "what", "sequences", "reel_segments_s", "src_t_used",
                "mag_640_med", "mag_640_p90", "mag_640_max", "mag_1920_med", "mag_1920_p90", "mag_1920_max", "screen_frac_max", "frames", "held_frames"])
    for sh in man["shots"]:
        for u in sh["uses"]:
            w.writerow([sh["id"], f"{sh['window'][0]}-{sh['window'][1]}", sh["code"], u["site"], u["what"], " ".join(u["sequences"]),
                        "; ".join(f"{a:.2f}-{b:.2f}" for a, b in u["segments"]), f"{u['src_t'][0]}-{u['src_t'][1]}",
                        u["mag640_med"], u["mag640_p90"], u["mag640_max"], u["mag1920_med"], u["mag1920_p90"], u["mag1920_max"], u["screen_max"], u["frames"], u["held_frames"]])
for sh in man["shots"]:
    print(sh["id"], sh["sequences"], sh["frames_visible"], [(a, b) for a, b in sh["segments"]][:6])
    for u in sh["uses"]:
        print("    ", u["site"], u["sequences"], u["segments"][:4], "src", u["src_t"], "mag", u["mag640_med"], u["mag640_p90"], u["mag640_max"],
              "scr", u["screen_max"], "held", u["held_frames"], "/", u["frames"])

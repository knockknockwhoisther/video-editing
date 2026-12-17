"""Summarise the footage trace: per source shot -> reading sites, reel-time segments, source times used;
per draw site -> magnification (screen px per source px, at the 640x268 source and at the 1920x804 upload)."""
import json, glob, os, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
recs = {}
for p in glob.glob(os.path.join(HERE, "logs", "trace_*of4.jsonl")):
    for ln in open(p):
        d = json.loads(ln); recs[d["f"]] = d
F = sorted(recs)
print("frames traced:", len(F), "missing:", [f for f in range(750) if f not in recs][:20])


def segs(frames):
    frames = sorted(set(frames)); out = []
    for f in frames:
        if out and f == out[-1][1] + 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return [(a / 30, (b + 1) / 30) for a, b in out]


reads = collections.defaultdict(lambda: {"frames": [], "st": [], "smooth": set(), "sites": collections.Counter()})
reads_site = collections.defaultdict(lambda: {"frames": [], "shots": collections.Counter(), "st": []})
for f in F:
    for a, z, st, sm, site in recs[f]["reads"]:
        k = (a, z); r = reads[k]
        r["frames"].append(f); r["st"].append(st); r["smooth"].add(sm); r["sites"][site] += 1
        s = reads_site[site]; s["frames"].append(f); s["shots"][k] += 1; s["st"].append(st)
draws = collections.defaultdict(lambda: {"frames": [], "mag": [], "area": [], "shape": collections.Counter()})
for f in F:
    for d in recs[f]["draws"]:
        if len(d) < 6:
            continue
        site, iw, ih, mag, area, al = d
        x = draws[site]
        x["frames"].append(f); x["shape"][(iw, ih)] += 1
        if area >= 0.01:                       # a meaningful part of the screen (>=1% of the frame)
            x["mag"].append(mag); x["area"].append(area)
out = {"shots": {}, "read_sites": {}, "draw_sites": {}}
print("\n=== SHOTS")
for k in sorted(reads):
    r = reads[k]
    sg = segs(r["frames"])
    out["shots"][f"{k[0]:.1f}-{k[1]:.1f}"] = {"segments": sg, "st_min": min(r["st"]), "st_max": max(r["st"]),
                                             "smooth": sorted(r["smooth"]), "sites": dict(r["sites"])}
    print(f"{k}  st {min(r['st']):.2f}-{max(r['st']):.2f}  frames {len(set(r['frames']))}  segs {[(round(a,2),round(b,2)) for a,b in sg]}")
    for s, c in r["sites"].most_common():
        print("      ", s, c)
print("\n=== DRAW SITES")
for s in sorted(draws):
    x = draws[s]
    m = np.array(x["mag"]) if x["mag"] else np.array([0.0])
    ar = np.array(x["area"]) if x["area"] else np.array([0.0])
    sg = segs(x["frames"])
    out["draw_sites"][s] = {"segments": sg, "shapes": {f"{a}x{b}": c for (a, b), c in x["shape"].items()},
                            "mag_med": float(np.median(m)), "mag_p90": float(np.percentile(m, 90)), "mag_max": float(m.max()),
                            "area_max": float(ar.max()), "n_visible": len(x["mag"])}
    print(f"{s:45s} shapes {dict(x['shape'])}  vis {len(x['mag'])}  mag med {np.median(m):.2f} p90 {np.percentile(m,90):.2f} max {m.max():.1f}  area max {ar.max():.3f}  segs {[(round(a,2),round(b,2)) for a,b in sg][:6]}")
json.dump(out, open(os.path.join(HERE, "trace_summary.json"), "w"), indent=1)

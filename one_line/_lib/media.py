"""ONE LINE source-media registry ("Replace Footage").

The film never names a video file.  Every footage read in the code is ol.frame(a, z, t): a SHOT, i.e. a window
(a .. z seconds) on the project's logical source timeline, and a time t inside it.  This module resolves a shot to
the media file that currently backs it:

    registry.json
      media:  MEDIA_ID -> file path, size, fps, duration, codec, sha256, offset_s, scale_to_logical
      shots:  SHOT_ID  -> logical window (a, z), media id, code references, usages (from the Phase 1 manifest),
                          history of every replacement
      history: every change to the registry (who / what / when)

Logical time and logical pixel space are those of the original source (MEDIA_SRC, 640x268): tracking data, source
time codes and windows in the code stay valid whatever file backs a shot.  A media entry maps logical -> file:
    file_time = logical_time + offset_s           (the 1080p upload runs one frame later: offset_s = 1/24)
    file_px   = logical_px * scale_to_logical      (3.0 for 1920x804)

Active only when the environment variable OL_MEDIA_REGISTRY names a registry file (film7's runner sets it).
Without it every caller gets the original 640x268 file exactly as before, so earlier iterations re-render unchanged.

CLI (python3 one_line/_lib/media.py ...):
    list                                   shots, the media behind each, usage summary
    probe PATH                             technical metadata of a file
    check MEDIA_ID|PATH [--shot ID|all]    compatibility of a (registered or new) file against shots: fps, aspect,
                                           duration covering each window, measured time offset, measured scale
    register PATH --id MEDIA_ID [--offset auto|S]   add a media file (offset measured against MEDIA_SRC if auto)
    replace SHOT_ID|all --media MEDIA_ID [--note TEXT]   point shots at a media file (after check passes)
    revert SHOT_ID|all                     back to the previous media of each shot
    affected SHOT_ID|all                   reel frames whose pixels depend on these shots (re-render list)
    retime SHOT_ID --window A,Z --take T0,T1 [--note TEXT]
                                           Phase 3: give a shot a new logical window inside its own continuous take
                                           (T0..T1 = the camera cuts around it, logical time).  The shot keeps its
                                           permanent ID; the new window is added to window_index as an alias, so code
                                           still using the old window resolves unchanged.  Refused if the window
                                           leaves the take (never across a camera cut).
"""
import os, sys, json, time, shutil, subprocess, hashlib, functools

LIB = os.path.dirname(os.path.abspath(__file__))
ONE_LINE = os.path.dirname(LIB)
PROJ = os.path.dirname(ONE_LINE)
DEFAULT_REG = os.path.join(ONE_LINE, "media", "registry.json")
MANIFEST = os.path.join(ONE_LINE, "stage7", "iteration_03", "phase1_audit", "manifest.json")
LOGICAL_W, LOGICAL_H, LOGICAL_FPS = 640, 268, 24


def active_path():
    v = os.environ.get("OL_MEDIA_REGISTRY", "")
    return None if v in ("", "off") else v


@functools.lru_cache(maxsize=4)
def _load(path, mtime):
    return json.load(open(path))


def load(path=None):
    path = path or active_path() or DEFAULT_REG
    return _load(path, os.path.getmtime(path))


def save(reg, path=None, why=""):
    path = path or DEFAULT_REG
    os.makedirs(os.path.join(os.path.dirname(path), "history"), exist_ok=True)
    if os.path.exists(path):                       # every previous state is kept
        stamp = time.strftime("%Y%m%d-%H%M%S")
        shutil.copy2(path, os.path.join(os.path.dirname(path), "history", f"registry_{stamp}.json"))
    reg.setdefault("history", []).append({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "change": why})
    tmp = path + ".tmp"
    json.dump(reg, open(tmp, "w"), indent=1)
    os.replace(tmp, path)


def _abs(p):
    return p if os.path.isabs(p) else os.path.join(PROJ, p)


# ------------------------------------------------------------------ resolution (used by sb.core / cx at render time)
def resolve(a, z):
    """Media for the shot with logical window (a, z): dict(path, w, h, fps, offset_s, scale, media_id, shot_id),
    or None when no registry is active (callers then use the original file)."""
    if not active_path():
        return None
    reg = load()
    key = f"{round(a, 3)}-{round(z, 3)}"
    sid = reg["window_index"].get(key)
    mid = reg["shots"][sid]["media"] if sid else reg["default_media"]
    m = reg["media"][mid]
    return {"path": _abs(m["path"]), "w": m["width"], "h": m["height"], "fps": m["fps"], "offset_s": m["offset_s"],
            "scale": m["scale_to_logical"], "media_id": mid, "shot_id": sid}


# ------------------------------------------------------------------ probing and checks
def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,color_primaries,bit_rate,start_time:"
                          "format=duration,size", "-of", "json", path], capture_output=True, text=True).stdout
    d = json.loads(out); s = d["streams"][0]; f = d["format"]
    num, den = (int(x) for x in s["r_frame_rate"].split("/"))
    return {"codec": f"{s.get('codec_name')} {s.get('profile', '')}".strip(), "width": int(s["width"]),
            "height": int(s["height"]), "fps": num / den, "pix_fmt": s.get("pix_fmt"),
            "colour": s.get("color_primaries"), "bitrate": int(s.get("bit_rate") or 0),
            "duration": float(f["duration"]), "size": int(f["size"]), "start_time": float(s.get("start_time") or 0)}


def sha256(path, limit=None):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for ch in iter(lambda: fh.read(1 << 22), b""):
            h.update(ch)
    return h.hexdigest()


def _gray(path, t, w=160, h=67, n=1):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.4f}", "-i", path, "-frames:v", str(n), "-vf",
                          f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def measure_offset(ref_path, new_path, times, fps=24):
    """Frame offset of new_path against ref_path (new_time = ref_time + offset), from picture matching at `times`.
    Returns (offset_s, per-time list of (t, frames, error))."""
    import numpy as np
    res = []
    for t in times:
        a = _gray(ref_path, t)[0]
        B = _gray(new_path, t - 6 / fps, n=13)
        errs = [float(np.abs(a - b).mean()) for b in B]
        i = int(np.argmin(errs))
        res.append((t, i - 6, round(errs[i], 2)))
    frames = [r[1] for r in res]
    off = max(set(frames), key=frames.count)
    return off / fps, res


def check(reg, media, shots):
    """Compatibility report of `media` (registry entry dict with a path) for the given shot ids."""
    rep = {"media": media["path"], "ok": True, "issues": [], "shots": {}}
    lw, lh = LOGICAL_W, LOGICAL_H
    if abs(media["fps"] - LOGICAL_FPS) > 1e-3:
        rep["ok"] = False; rep["issues"].append(f"frame rate {media['fps']} != {LOGICAL_FPS}: source timing would be re-mapped")
    asp, lasp = media["width"] / media["height"], lw / lh
    if abs(asp / lasp - 1) > 0.002:
        rep["ok"] = False
        rep["issues"].append(f"aspect {asp:.4f} != {lasp:.4f}: framing differs; needs an explicit fit decision "
                             f"(never stretched, never silently cropped)")
    for sid in shots:
        s = reg["shots"][sid]; a, z = s["window"]
        fa, fz = a - 0.5 + media["offset_s"], z + 0.5 + media["offset_s"]       # Clip pads the window by 0.5 s
        okd = fa >= 0 and fz <= media["duration"]
        rep["shots"][sid] = {"window": [a, z], "file_range": [round(fa, 3), round(fz, 3)], "covered": okd}
        if not okd:
            rep["ok"] = False; rep["issues"].append(f"{sid}: file does not cover {fa:.2f}-{fz:.2f} s")
    return rep


def affected(shot_ids):
    """Reel frames (0..749) whose pixels depend on the shots (from the Phase 1 visibility trace), plus a margin
    of one frame either side for motion blur sub-samples."""
    man = json.load(open(MANIFEST))
    fr = set()
    for s in man["shots"]:
        if shot_ids == "all" or s["id"] in shot_ids:
            for u in s["uses"]:
                for x, y in u["segments"]:
                    fr.update(range(max(0, int(round(x * 30)) - 1), min(750, int(round(y * 30)) + 1)))
    return sorted(fr)


# ------------------------------------------------------------------ registry creation (from the Phase 1 manifest)
def init(path=DEFAULT_REG):
    man = json.load(open(MANIFEST))
    src = os.path.join("source", "footage", "superbike_footage_640x268.mp4")
    p = probe(_abs(src))
    reg = {"about": "ONE LINE source-media registry. See one_line/_lib/media.py.",
           "logical_space": {"width": LOGICAL_W, "height": LOGICAL_H, "fps": LOGICAL_FPS,
                             "note": "windows, source times and tracking data in the code are in this space"},
           "default_media": "MEDIA_SRC",
           "media": {"MEDIA_SRC": dict(path=src, width=p["width"], height=p["height"], fps=p["fps"], duration=p["duration"],
                                       codec=p["codec"], bitrate=p["bitrate"], colour=p["colour"], sha256=sha256(_abs(src)),
                                       offset_s=0.0, scale_to_logical=1.0, note="original source (read-only)")},
           "shots": {}, "window_index": {}, "history": []}
    for s in man["shots"]:
        a, z = s["window"]
        reg["shots"][s["id"]] = {"window": [a, z], "media": "MEDIA_SRC", "code": s["code"],
                                 "sequences": s["sequences"], "segments": s["segments"],
                                 "usages": [{"site": u["site"], "what": u["what"], "segments": u["segments"]} for u in s["uses"]],
                                 "history": [{"time": time.strftime("%Y-%m-%d %H:%M:%S"), "media": "MEDIA_SRC", "note": "initial"}]}
        reg["window_index"][f"{round(a, 3)}-{round(z, 3)}"] = s["id"]
    save(reg, path, "registry created from the Phase 1 manifest (14 shots, all on MEDIA_SRC)")
    return reg


def _shots_arg(reg, x):
    return list(reg["shots"]) if x == "all" else x.split(",")


def main(argv):
    cmd = argv[0]
    regp = active_path() or DEFAULT_REG
    if cmd == "init":
        init(regp); print("created", regp); return
    reg = json.load(open(regp))
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
    if cmd == "list":
        for sid, s in reg["shots"].items():
            m = reg["media"][s["media"]]
            print(f"{sid:18s} {s['media']:16s} {m['width']}x{m['height']}  seq {','.join(s['sequences']):24s} uses {len(s['usages'])}")
    elif cmd == "probe":
        print(json.dumps(probe(argv[1]), indent=1))
    elif cmd == "check":
        tgt = argv[1]
        if tgt in reg["media"]:
            media = dict(reg["media"][tgt]); media["path"] = _abs(media["path"])
        else:
            p = probe(tgt); off, _ = measure_offset(_abs(reg["media"]["MEDIA_SRC"]["path"]), tgt, [60, 300, 600, 880])
            media = dict(path=tgt, width=p["width"], height=p["height"], fps=p["fps"], duration=p["duration"], offset_s=off)
        print(json.dumps(check(reg, media, _shots_arg(reg, opt("--shot", "all"))), indent=1))
    elif cmd == "register":
        path, mid = argv[1], opt("--id")
        p = probe(_abs(path))
        ref = _abs(reg["media"]["MEDIA_SRC"]["path"])
        offs = opt("--offset", "auto")
        if offs == "auto":
            off, rows = measure_offset(ref, _abs(path), [47.0, 246.0, 280.0, 490.0, 619.0, 666.0, 720.0, 880.0])
            if len(set(r[1] for r in rows)) != 1:
                sys.exit(f"offset not constant across the file: {rows}; resolve before registering")
        else:
            off, rows = float(offs), []
        reg["media"][mid] = dict(path=os.path.relpath(_abs(path), PROJ), width=p["width"], height=p["height"], fps=p["fps"],
                                 duration=p["duration"], codec=p["codec"], bitrate=p["bitrate"], colour=p["colour"],
                                 sha256=sha256(_abs(path)), offset_s=off, scale_to_logical=p["width"] / LOGICAL_W,
                                 offset_evidence=rows, note=opt("--note", ""))
        save(reg, regp, f"registered {mid} ({p['width']}x{p['height']}, offset {off:+.4f} s)")
        print("registered", mid, "offset", off, rows)
    elif cmd == "replace":
        mid = opt("--media"); shots = _shots_arg(reg, argv[1])
        media = dict(reg["media"][mid]); media["path"] = _abs(media["path"])
        rep = check(reg, media, shots)
        if not rep["ok"] and "--force" not in argv:
            print(json.dumps(rep, indent=1)); sys.exit("check failed: nothing replaced")
        for sid in shots:
            s = reg["shots"][sid]
            s["history"].append({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "media": mid, "previous": s["media"],
                                 "note": opt("--note", "")})
            s["media"] = mid
        save(reg, regp, f"replace {len(shots)} shot(s) -> {mid}: {','.join(shots)}")
        print(f"replaced {len(shots)} shots -> {mid}; affected reel frames: {len(affected(shots if argv[1] != 'all' else 'all'))}")
    elif cmd == "revert":
        shots = _shots_arg(reg, argv[1])
        for sid in shots:
            s = reg["shots"][sid]; prev = s["history"][-1].get("previous")
            if prev:
                s["history"].append({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "media": prev, "previous": s["media"], "note": "revert"})
                s["media"] = prev
        save(reg, regp, f"revert {','.join(shots)}")
    elif cmd == "retime":
        sid = argv[1]
        a, z = (float(x) for x in opt("--window").split(","))
        t0, t1 = (float(x) for x in opt("--take").split(","))
        if not (t0 <= a < z <= t1):
            sys.exit(f"refused: window {a}-{z} leaves the take {t0}-{t1} (camera cut)")
        sh = reg["shots"][sid]
        key = f"{round(a, 3)}-{round(z, 3)}"
        reg["window_index"][key] = sid
        sh.setdefault("windows", [list(sh["window"])])
        if [a, z] not in sh["windows"]:
            sh["windows"].append([a, z])
        sh["take"] = [t0, t1]
        sh["history"].append({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "media": sh["media"],
                              "retime": [a, z], "take": [t0, t1], "note": opt("--note", "")})
        save(reg, regp, f"retime {sid} -> {key} (take {t0}-{t1})")
        print(f"{sid}: window {key} added (take {t0}-{t1}); windows now {sh['windows']}")
    elif cmd == "affected":
        fr = affected("all" if argv[1] == "all" else argv[1].split(","))
        print(len(fr), "frames;", f"{fr[0]}..{fr[-1]}" if fr else "")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

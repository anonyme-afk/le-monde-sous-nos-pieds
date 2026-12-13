#!/usr/bin/env python3
"""Rendu du film : images SVG (Chrome/Playwright) -> segments MP4 (FFmpeg) -> film final.

Usage :
  python render.py --test            rend les 20 premières secondes
  python render.py                   rend le film complet (4 processus en parallèle)
  python render.py --from 600 --to 720 --workers 1

Chaque segment est rendu par un processus indépendant (une page Chrome par
segment), encodé en H.264, puis concaténé avec la piste son.
"""
import argparse, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROJ = ROOT
while not os.path.isdir(os.path.join(PROJ, "tools", "piper")) and os.path.dirname(PROJ) != PROJ:
    PROJ = os.path.dirname(PROJ)
FF = os.path.join(PROJ, "tools", "ffmpeg", "ffmpeg-9.1-essentials_build", "bin", "ffmpeg.exe")
FPS = 24


def render_segment(args):
    idx, t0, t1, out = args
    from playwright.sync_api import sync_playwright
    url = "file:///" + os.path.join(ROOT, "render.html").replace("\\", "/")
    n = int(round((t1 - t0) * FPS))
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True, args=["--disable-gpu-vsync", "--disable-frame-rate-limit"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.goto(url)
        pg.wait_for_function("() => window.__ready === true", timeout=120000)
        cdp = pg.context.new_cdp_session(pg)
        tmp = out + ".frames"
        os.makedirs(tmp, exist_ok=True)
        t_start = time.time()
        for i in range(n):
            t = t0 + i / FPS
            pg.evaluate("(t) => window.__renderAt(t)", t)
            r = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 94, "optimizeForSpeed": True})
            import base64
            with open(os.path.join(tmp, "f%06d.jpg" % i), "wb") as f:
                f.write(base64.b64decode(r["data"]))
            if i % 240 == 0 and i:
                el = time.time() - t_start
                print(f"[seg {idx}] {i}/{n} images, {el:.0f}s, reste ~{el / i * (n - i):.0f}s", flush=True)
        b.close()
    # encodage du segment
    cmd = [FF, "-hide_banner", "-loglevel", "error", "-y", "-framerate", str(FPS),
           "-i", os.path.join(tmp, "f%06d.jpg"),
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-r", str(FPS), out]
    subprocess.run(cmd, check=True)
    subprocess.run(["rm", "-rf", tmp])
    return idx, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--from", dest="t_from", type=float, default=0)
    ap.add_argument("--to", dest="t_to", type=float, default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seg", type=float, default=120.0, help="durée d'un segment (s)")
    ap.add_argument("--no-mux", action="store_true")
    a = ap.parse_args()
    film = json.load(open(os.path.join(ROOT, "src", "story", "film.json"), encoding="utf-8"))
    dur = film["duration"]
    t0 = a.t_from
    t1 = a.t_to if a.t_to is not None else dur
    if a.test:
        t0, t1 = 0, 20
    segdir = os.path.join(ROOT, "build", "segments_test" if a.test else "segments")
    os.makedirs(segdir, exist_ok=True)
    jobs = []
    t = t0
    idx = 0
    while t < t1 - 0.01:
        te = min(t1, t + a.seg)
        out = os.path.join(segdir, "seg_%04d.mp4" % idx)
        if not (os.path.exists(out) and os.path.getsize(out) > 1000):
            jobs.append((idx, t, te, out))
        t = te; idx += 1
    print(f"{len(jobs)} segments à rendre ({t0:.0f}s -> {t1:.0f}s)", flush=True)
    t_start = time.time()
    if a.workers <= 1:
        for j in jobs:
            render_segment(j)
    else:
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            for res in ex.map(render_segment, jobs):
                print("segment terminé:", res[1], flush=True)
    print(f"rendu en {time.time() - t_start:.0f}s", flush=True)
    # concaténation
    segs = sorted(f for f in os.listdir(segdir) if f.endswith(".mp4"))
    lst = os.path.join(segdir, "liste.txt")
    with open(lst, "w") as f:
        for s in segs:
            f.write("file '%s'\n" % os.path.join(segdir, s).replace("\\", "/"))
    video = os.path.join(ROOT, "build", "video_test.mp4" if a.test else "video_muette.mp4")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", lst, "-c", "copy", video], check=True)
    print("vidéo:", video)
    if a.no_mux:
        return
    # mux avec la piste son
    sound = os.path.join(ROOT, "audio", "mix", "piste_son.wav")
    final = os.path.join(ROOT, "exports", "FILM_FINAL.mp4")
    os.makedirs(os.path.dirname(final), exist_ok=True)
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y",
                    "-i", video, "-ss", str(t0), "-t", str(t1 - t0), "-i", sound,
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", final], check=True)
    print("film final:", final)


if __name__ == "__main__":
    main()

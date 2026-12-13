#!/usr/bin/env python3
"""Lip-sync Rhubarb en parallèle (le traitement d'une réplique est indépendant).

Sortie : src/story/lipsync.json = { lineId: [{t0, t1, v}, ...] }
"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROJ = ROOT
while not os.path.isdir(os.path.join(PROJ, "tools", "piper")) and os.path.dirname(PROJ) != PROJ:
    PROJ = os.path.dirname(PROJ)
RHUBARB = os.path.join(PROJ, "tools", "rhubarb", "Rhubarb-Lip-Sync-1.14.0-Windows", "rhubarb.exe")


def rhubarb_one(job):
    lid, wav, rh = job
    fd, out = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    try:
        r = subprocess.run([rh, "-r", "phonetic", "-q", "-f", "json", "--machineReadable", "-o", out, wav],
                           capture_output=True, text=True)
        if r.returncode not in (0, 2):
            return lid, None, "rhubarb %d: %s" % (r.returncode, r.stderr[-400:])
        j = json.load(open(out, encoding="utf-8"))
        return lid, [dict(t0=round(c["start"], 3), t1=round(c["end"], 3), v=c["value"]) for c in j["mouthCues"]], None
    finally:
        os.unlink(out)


def main():
    story = json.load(open(os.path.join(ROOT, "src", "story", "script.json"), encoding="utf-8"))
    out_path = os.path.join(ROOT, "src", "story", "lipsync.json")
    data = json.load(open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {}
    jobs = []
    for line in story["lines"]:
        if line["id"] in data:
            continue
        wav = os.path.join(ROOT, "voices", line["char"], line["id"] + ".wav")
        if os.path.exists(wav):
            jobs.append((line["id"], wav, RHUBARB))
    print("%d répliques à traiter" % len(jobs), flush=True)
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(rhubarb_one, j) for j in jobs]
        for k, f in enumerate(as_completed(futs), 1):
            lid, seq, err = f.result()
            if err:
                print("ERREUR", lid, err, file=sys.stderr)
                continue
            data[lid] = seq
            if k % 10 == 0:
                json.dump(data, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
                print("%d/%d" % (k, len(jobs)), flush=True)
    json.dump(data, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
    print("terminé : %d répliques synchronisées" % len(data))


if __name__ == "__main__":
    main()

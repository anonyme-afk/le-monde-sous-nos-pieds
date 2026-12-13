#!/usr/bin/env python3
"""Lip-sync Rhubarb : pour chaque réplique, produit une séquence de visèmes.

Sortie : src/story/lipsync.json = { lineId: [{t0, t1, v}, ...] }
  v ∈ A B C D E F G H X (jeu de visèmes Rhubarb ; X = repos).

Rhubarb 1.14 (Windows) analyse le WAV et renvoie un JSON de bouche.
"""
import json, os, subprocess, sys, glob, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROJ = ROOT
while not os.path.isdir(os.path.join(PROJ, "tools", "piper")) and os.path.dirname(PROJ) != PROJ:
    PROJ = os.path.dirname(PROJ)
RHUBARB = os.path.join(PROJ, "tools", "rhubarb", "Rhubarb-Lip-Sync-1.14.0-Windows", "rhubarb.exe")


def rhubarb(wav):
    """Rhubarb ecrit le JSON dans un fichier (stdout ne contient que les logs)."""
    import tempfile
    fd, out = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    try:
        r = subprocess.run([RHUBARB, "-f", "json", "--machineReadable", "-o", out, wav],
                           capture_output=True, text=True)
        if r.returncode not in (0, 2):
            raise SystemExit("rhubarb a echoue (%d) sur %s : %s" % (r.returncode, wav, r.stderr[-1500:]))
        return json.load(open(out, encoding="utf-8"))
    finally:
        os.unlink(out)


def main():
    story = json.load(open(os.path.join(ROOT, "src", "story", "script.json"), encoding="utf-8"))
    out_path = os.path.join(ROOT, "src", "story", "lipsync.json")
    data = json.load(open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {}
    t0 = time.time()
    n = 0
    for line in story["lines"]:
        lid = line["id"]
        if lid in data:
            continue
        wav = os.path.join(ROOT, "voices", line["char"], lid + ".wav")
        if not os.path.exists(wav):
            print("manquant:", wav, file=sys.stderr)
            continue
        mouth = rhubarb(wav)
        seq = [dict(t0=round(c["start"], 3), t1=round(c["end"], 3), v=c["value"]) for c in mouth["mouthCues"]]
        data[lid] = seq
        n += 1
        if n % 10 == 0:
            json.dump(data, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
            print(f"{n} répliques synchronisées ({time.time()-t0:.0f}s)", flush=True)
    json.dump(data, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"terminé : {len(data)} répliques dans {out_path}")


if __name__ == "__main__":
    main()

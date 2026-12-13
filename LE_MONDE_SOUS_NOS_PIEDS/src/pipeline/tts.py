#!/usr/bin/env python3
"""Génération des voix françaises avec Piper TTS (local, gratuit).

Chaque personnage a une voix de base (modèle Piper français) et une chaîne
d'effets FFmpeg qui lui donne son timbre propre (hauteur, résonance, souffle).
Chaque émotion module en plus la vitesse, la hauteur et la présence.

Usage :
  python tts.py --line ELIAS_001 --char elias --emotion curious --text "..."
  python tts.py --all          (génère toutes les répliques du scénario)
"""
import argparse, json, os, subprocess, sys, tempfile, glob

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# remonte jusqu'au dossier qui contient l'outillage téléchargé (tools/)
PROJ = ROOT
while not os.path.isdir(os.path.join(PROJ, "tools", "piper")) and os.path.dirname(PROJ) != PROJ:
    PROJ = os.path.dirname(PROJ)
PIPER = os.path.join(PROJ, "tools", "piper", "piper", "piper.exe")
FF = os.path.join(PROJ, "tools", "ffmpeg", "ffmpeg-9.1-essentials_build", "bin", "ffmpeg.exe")
VOICES = os.path.join(PROJ, "tools", "voices")
OUT = os.path.join(ROOT, "voices")

# Voix de base : modèle Piper + transformation pour obtenir 5 identités distinctes.
# pitch  : changement de hauteur (rubberband = conserve la durée naturelle)
# speed  : vitesse de débit
# eq     : coloration (basses/médiums/aigus)
# room   : petite réverbération de scène
BASE = {
    "elias":    dict(model="gilles", pitch=1.13, speed=1.04, eq="highpass=f=110,equalizer=f=2600:t=q:w=1.2:g=3,equalizer=f=250:t=q:w=1:g=-2", room="aecho=0.7:0.55:22:0.10"),
    "viktor":   dict(model="gilles", pitch=0.86, speed=0.93, eq="highpass=f=70,equalizer=f=180:t=q:w=1:g=4,equalizer=f=3200:t=q:w=1.4:g=-2", room="aecho=0.8:0.6:34:0.14"),
    "anna":     dict(model="mls",    pitch=1.02, speed=1.04, eq="highpass=f=140,equalizer=f=3000:t=q:w=1.2:g=2.5,equalizer=f=300:t=q:w=1:g=-1.5", room="aecho=0.7:0.5:18:0.08"),
    "soren":    dict(model="gilles", pitch=0.74, speed=0.86, eq="highpass=f=55,equalizer=f=120:t=q:w=1:g=5,equalizer=f=900:t=q:w=1.2:g=-1", room="aecho=0.85:0.65:48:0.20"),
    "narrateur":dict(model="gilles", pitch=0.97, speed=0.92, eq="highpass=f=90,equalizer=f=2200:t=q:w=1.2:g=1.5,equalizer=f=400:t=q:w=1:g=1", room="aecho=0.75:0.6:40:0.16"),
}

# Modulation par émotion : (multiplicateur de pitch, multiplicateur de vitesse, gain)
EMO = {
    "neutral":    (1.00, 1.00, 1.0),
    "curious":    (1.03, 1.03, 1.02),
    "worried":    (1.02, 0.95, 0.96),
    "afraid":     (1.06, 0.94, 0.95),
    "happy":      (1.04, 1.06, 1.05),
    "sad":        (0.97, 0.90, 0.92),
    "angry":      (0.98, 1.02, 1.08),
    "determined": (0.99, 0.98, 1.04),
    "calm":       (0.98, 0.95, 0.98),
    "awe":        (1.01, 0.93, 1.0),
    "urgent":     (1.04, 1.10, 1.06),
    "mysterious": (0.96, 0.90, 0.95),
}


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print(r.stdout[-2000:]); print(r.stderr[-2000:])
        raise SystemExit(f"échec: {cmd[0]}")
    return r


def synth(char, text, out_wav, emotion="neutral"):
    b = BASE[char]
    pm, sm, gain = EMO.get(emotion, EMO["neutral"])
    pitch = b["pitch"] * pm
    speed = b["speed"] * sm
    model = os.path.join(VOICES, b["model"] + ".onnx")
    with tempfile.TemporaryDirectory() as td:
        raw = os.path.join(td, "raw.wav")
        txt = os.path.join(td, "t.txt")
        with open(txt, "w", encoding="utf-8") as f:
            f.write(text.strip() + "\n")
        # Piper lit le texte sur stdin et écrit un WAV.
        with open(txt, "rb") as fin:
            subprocess.run([PIPER, "--model", model, "--output_file", raw, "-q"],
                           stdin=fin, capture_output=True)
        if not os.path.exists(raw):
            raise SystemExit("Piper n'a rien produit pour: " + text)
        # Chaîne d'effets : vitesse, hauteur, coloration, présence, réverbération.
        af = (f"atempo={speed:.3f},rubberband=pitch={pitch:.3f},"
              f"{b['eq']},{b['room']},"
              f"acompressor=threshold=0.12:ratio=3:attack=8:release=140,"
              f"volume={gain:.2f},loudnorm=I=-17:TP=-2:LRA=9")
        run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", raw,
             "-af", af, "-ar", "24000", "-ac", "1", out_wav])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--line"); ap.add_argument("--char"); ap.add_argument("--text")
    ap.add_argument("--emotion", default="neutral"); ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if a.all:
        story = json.load(open(os.path.join(ROOT, "src", "story", "script.json"), encoding="utf-8"))
        for line in story["lines"]:
            out = os.path.join(OUT, line["char"], line["id"] + ".wav")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            if os.path.exists(out):
                continue
            synth(line["char"], line["text"], out, line.get("emotion", "neutral"))
            print("ok", line["id"], flush=True)
    else:
        os.makedirs(os.path.join(OUT, a.char), exist_ok=True)
        out = os.path.join(OUT, a.char, a.line + ".wav")
        synth(a.char, a.text, out, a.emotion)
        print(out)


if __name__ == "__main__":
    main()
